package config

import (
	"bufio"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"

	githubx "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/githubx"
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
	util "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/util"
)

const (
	OlafConfigFilename = "olaf-config.json"
)

var ErrSeedPromptAborted = errors.New("user aborted seed entry")

// ResolveSeed loads seed information using priority:
// 1) .olaf/olaf-config.json (local .olaf folder)
// 2) ~/.olaf-global/olaf-config.json (global)
// 3) Current Git repository detection (git remote get-url origin)
// 4) Interactive prompt (when allowed)
// 5) Defaults (from parameters)
//
// Detection stops at the first valid configuration (repo/branch verified via GitHub API)
func ResolveSeed(defaults model.Seed, token string, verbose bool, allowPrompt bool) (*model.Seed, string, error) {
	defaults.Organization = strings.TrimSpace(defaults.Organization)
	defaults.Repo = strings.TrimSpace(defaults.Repo)
	defaults.Branch = strings.TrimSpace(defaults.Branch)
	if defaults.Organization == "" || defaults.Repo == "" {
		return nil, "", errors.New("invalid default seed configuration")
	}
	if defaults.Branch == "" {
		defaults.Branch = "main"
	}

	home, err := os.UserHomeDir()
	if err != nil {
		return nil, "", fmt.Errorf("resolve seed: user home: %w", err)
	}
	globalConfig := filepath.Join(home, ".olaf-global", OlafConfigFilename)
	
	// Updated priority order:
	// 1. .olaf/olaf-config.json (local .olaf folder)
	// 2. ~/.olaf-global/olaf-config.json (global)
	// 3. Current Git repository detection
	// 4. Defaults (handled later)
	candidates := []struct {
		Path   string
		Source string
	}{
		{Path: filepath.Join(".olaf", OlafConfigFilename), Source: "local-olaf"},
		{Path: globalConfig, Source: "global"},
	}

	for _, candidate := range candidates {
		seed, err := loadSeedFile(candidate.Path)
		if err != nil {
			if verbose && !errors.Is(err, os.ErrNotExist) {
				fmt.Printf("[TRACE] seed: skip %s (%v)\n", candidate.Path, err)
			}
			continue
		}
		if verbose {
			fmt.Printf("[TRACE] seed: loaded %s (org=%s repo=%s branch=%s)\n",
				candidate.Path, strings.TrimSpace(seed.Organization), strings.TrimSpace(seed.Repo), strings.TrimSpace(seed.Branch))
		}
		finalBranch, usedFallback, err := validateSeed(seed.Organization, seed.Repo, seed.Branch, token)
		if err != nil {
			if verbose {
				fmt.Printf("[TRACE] seed: invalid %s (%v)\n", candidate.Path, err)
			}
			continue
		}
		seed.Organization = strings.TrimSpace(seed.Organization)
		seed.Repo = strings.TrimSpace(seed.Repo)
		seed.Branch = finalBranch
		if candidate.Source == "local-olaf" {
			if err := ensureGlobalSeed(globalConfig, *seed, false); err != nil && verbose {
				fmt.Printf("[TRACE] seed: unable to sync global copy (%v)\n", err)
			}
		} else if candidate.Source == "global" && usedFallback {
			if err := ensureGlobalSeed(candidate.Path, *seed, true); err != nil && verbose {
				fmt.Printf("[TRACE] seed: unable to update global seed (%v)\n", err)
			}
		}
		if usedFallback && verbose {
			fmt.Printf("[TRACE] seed: branch fallback to %s\n", finalBranch)
		}
		return seed, candidate.Source, nil
	}

	// Try to detect current Git repository
	if verbose {
		fmt.Printf("[TRACE] seed: no config file found, attempting Git repository detection\n")
	}
	if gitSeed, err := detectCurrentGitRepo(verbose); err == nil {
		if verbose {
			fmt.Printf("[TRACE] seed: detected Git repo %s/%s@%s\n", gitSeed.Organization, gitSeed.Repo, gitSeed.Branch)
		}
		// Validate the detected repository
		finalBranch, usedFallback, err := validateSeed(gitSeed.Organization, gitSeed.Repo, gitSeed.Branch, token)
		if err == nil {
			gitSeed.Branch = finalBranch
			if verbose && usedFallback {
				fmt.Printf("[TRACE] seed: Git repo branch fallback to %s\n", finalBranch)
			}
			// Save detected config for future use
			localOlafConfig := filepath.Join(".olaf", OlafConfigFilename)
			if err := SaveSeed(localOlafConfig, *gitSeed); err == nil {
				if verbose {
					fmt.Printf("[TRACE] seed: saved detected config to %s\n", localOlafConfig)
				}
			}
			if err := ensureGlobalSeed(globalConfig, *gitSeed, false); err != nil && verbose {
				fmt.Printf("[TRACE] seed: unable to sync global copy (%v)\n", err)
			}
			return gitSeed, "git-detected", nil
		} else if verbose {
			fmt.Printf("[TRACE] seed: Git repo validation failed (%v)\n", err)
		}
	} else if verbose {
		fmt.Printf("[TRACE] seed: Git repo detection failed (%v)\n", err)
	}

	if !allowPrompt {
		return nil, "", errors.New("olaf-config.json not found; run interactively or create .olaf/olaf-config.json")
	}

	seed, err := promptForSeed(defaults, token)
	if err != nil {
		return nil, "", err
	}
	if err := SaveSeed(filepath.Join(".", OlafConfigFilename), *seed); err != nil {
		return nil, "", err
	}
	if err := ensureGlobalSeed(globalConfig, *seed, false); err != nil {
		return nil, "", err
	}
	return seed, "prompt", nil
}

// SaveSeed writes a seed file to the provided path, creating parent directories.
func SaveSeed(path string, seed model.Seed) error {
	seed.Organization = strings.TrimSpace(seed.Organization)
	seed.Repo = strings.TrimSpace(seed.Repo)
	seed.Branch = strings.TrimSpace(seed.Branch)
	if seed.Organization == "" || seed.Repo == "" {
		return errors.New("seed requires organization and repo")
	}
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	b, err := json.MarshalIndent(seed, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, b, 0o644)
}

func ensureGlobalSeed(path string, seed model.Seed, overwrite bool) error {
	if strings.TrimSpace(path) == "" {
		return nil
	}
	if _, err := os.Stat(path); err == nil {
		if !overwrite {
			return nil
		}
	} else if !errors.Is(err, os.ErrNotExist) {
		return err
	}
	return SaveSeed(path, seed)
}

func loadSeedFile(path string) (*model.Seed, error) {
	b, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	var seed model.Seed
	if err := json.Unmarshal(b, &seed); err == nil && strings.TrimSpace(seed.Organization) != "" && strings.TrimSpace(seed.Repo) != "" {
		return &model.Seed{
			Organization: strings.TrimSpace(seed.Organization),
			Repo:         strings.TrimSpace(seed.Repo),
			Branch:       strings.TrimSpace(seed.Branch),
			Experimental: seed.Experimental,
		}, nil
	}
	// Support olaf-config.json style with registry-repo + branch
	var cfg struct {
		RegistryRepo string `json:"registry-repo"`
		Branch       string `json:"branch"`
		Experimental bool   `json:"experimental"`
	}
	if err := json.Unmarshal(b, &cfg); err == nil && strings.TrimSpace(cfg.RegistryRepo) != "" {
		ref, perr := util.ParseGitHubURL(strings.TrimSpace(cfg.RegistryRepo))
		if perr == nil && strings.TrimSpace(ref.Owner) != "" && strings.TrimSpace(ref.Repo) != "" {
			return &model.Seed{
				Organization: ref.Owner,
				Repo:         ref.Repo,
				Branch:       strings.TrimSpace(cfg.Branch),
				Experimental: cfg.Experimental,
			}, nil
		}
	}
	var legacy struct {
		Repository string `json:"repository"`
		Branch     string `json:"branch"`
	}
	if err := json.Unmarshal(b, &legacy); err == nil && strings.TrimSpace(legacy.Repository) != "" {
		ref, err := util.ParseGitHubURL(strings.TrimSpace(legacy.Repository))
		if err != nil {
			return nil, err
		}
		return &model.Seed{
			Organization: ref.Owner,
			Repo:         ref.Repo,
			Branch:       strings.TrimSpace(legacy.Branch),
		}, nil
	}
	return nil, errors.New("seed file missing required fields")
}

func promptForSeed(defaults model.Seed, token string) (*model.Seed, error) {
	reader := bufio.NewReader(os.Stdin)
	for {
		fmt.Printf("GitHub organization [%s] (type 'exit' to abort): ", defaults.Organization)
		org, _ := reader.ReadString('\n')
		org = strings.TrimSpace(org)
		if strings.EqualFold(org, "exit") {
			return nil, ErrSeedPromptAborted
		}
		if org == "" {
			org = defaults.Organization
		}

		fmt.Printf("Repository [%s]: ", defaults.Repo)
		repo, _ := reader.ReadString('\n')
		repo = strings.TrimSpace(repo)
		if strings.EqualFold(repo, "exit") {
			return nil, ErrSeedPromptAborted
		}
		if repo == "" {
			repo = defaults.Repo
		}

		fmt.Printf("Branch [%s]: ", defaults.Branch)
		branch, _ := reader.ReadString('\n')
		branch = strings.TrimSpace(branch)
		if strings.EqualFold(branch, "exit") {
			return nil, ErrSeedPromptAborted
		}

		finalBranch, usedFallback, err := validateSeed(org, repo, branch, token)
		if err != nil {
			fmt.Printf("  %v\n", err)
			continue
		}
		if usedFallback {
			fmt.Printf("  Branch not found; using 'main'.\n")
		}
		return &model.Seed{Organization: org, Repo: repo, Branch: finalBranch}, nil
	}
}

func validateSeed(org, repo, branch, token string) (string, bool, error) {
	org = strings.TrimSpace(org)
	repo = strings.TrimSpace(repo)
	branch = strings.TrimSpace(branch)

	if org == "" || repo == "" {
		return "", false, errors.New("organization and repo are required")
	}

	exists, err := githubx.RepoExists(githubx.Repo{Owner: org, Name: repo}, token)
	if err != nil {
		return "", false, err
	}
	if !exists {
		return "", false, fmt.Errorf("repository %s/%s not found", org, repo)
	}

	target := branch
	if target == "" {
		target = "main"
	}

	branchExists, err := githubx.BranchExists(githubx.Repo{Owner: org, Name: repo}, target, token)
	if err != nil {
		return "", false, err
	}
	if branchExists {
		return target, false, nil
	}

	if strings.EqualFold(target, "main") {
		return "", false, fmt.Errorf("branch %s not found", target)
	}

	fallback := "main"
	branchExists, err = githubx.BranchExists(githubx.Repo{Owner: org, Name: repo}, fallback, token)
	if err != nil {
		return "", false, err
	}
	if !branchExists {
		return "", false, fmt.Errorf("branch %s not found and fallback 'main' missing", target)
	}
	return fallback, true, nil
}

// detectCurrentGitRepo attempts to detect the current Git repository
// by reading the origin remote URL and current branch
func detectCurrentGitRepo(verbose bool) (*model.Seed, error) {
	// Get git remote URL
	cmd := exec.Command("git", "remote", "get-url", "origin")
	urlBytes, err := cmd.Output()
	if err != nil {
		return nil, fmt.Errorf("failed to get git remote origin: %w", err)
	}
	
	remoteURL := strings.TrimSpace(string(urlBytes))
	if remoteURL == "" {
		return nil, fmt.Errorf("git remote origin is empty")
	}
	
	// Parse GitHub URL
	repoRef, err := util.ParseGitHubURL(remoteURL)
	if err != nil {
		return nil, fmt.Errorf("failed to parse GitHub URL %s: %w", remoteURL, err)
	}
	
	if repoRef.Owner == "" || repoRef.Repo == "" {
		return nil, fmt.Errorf("invalid GitHub URL: %s", remoteURL)
	}
	
	// Get current branch
	cmd = exec.Command("git", "rev-parse", "--abbrev-ref", "HEAD")
	branchBytes, err := cmd.Output()
	if err != nil {
		return nil, fmt.Errorf("failed to get current git branch: %w", err)
	}
	
	branch := strings.TrimSpace(string(branchBytes))
	if branch == "" || branch == "HEAD" {
		branch = "main" // fallback to main for detached HEAD
	}
	
	return &model.Seed{
		Organization: repoRef.Owner,
		Repo:         repoRef.Repo,
		Branch:       branch,
	}, nil
}
