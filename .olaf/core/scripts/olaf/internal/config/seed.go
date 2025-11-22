package config

import (
	"bufio"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strings"

	githubx "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/githubx"
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
	util "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/util"
)

const (
	OlafConfigFilename = "olaf-config.json"
	LegacySeedFilename = "olaf-seed.json"
)

var ErrSeedPromptAborted = errors.New("user aborted seed entry")

// ResolveSeed loads seed information using priority:
// 1) local ./olaf-config.json
// 2) global ~/.olaf-global/olaf-config.json
// 3) legacy local ./.olaf/olaf-seed.json
// 4) legacy global ~/.olaf-global/olaf-seed.json
// then interactive prompt when allowed.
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
	globalLegacy := filepath.Join(home, ".olaf-global", LegacySeedFilename)
	candidates := []struct {
		Path   string
		Source string
	}{
		{Path: filepath.Join(".", OlafConfigFilename), Source: "local"},
		{Path: globalConfig, Source: "global"},
		{Path: filepath.Join(".olaf", LegacySeedFilename), Source: "legacy-local"},
		{Path: globalLegacy, Source: "legacy-global"},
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
		if candidate.Source == "local" {
			if err := ensureGlobalSeed(globalConfig, *seed, false); err != nil && verbose {
				fmt.Printf("[TRACE] seed: unable to sync global copy (%v)\n", err)
			}
		} else if (candidate.Source == "global" || candidate.Source == "legacy-global") && usedFallback {
			if err := ensureGlobalSeed(candidate.Path, *seed, true); err != nil && verbose {
				fmt.Printf("[TRACE] seed: unable to update global seed (%v)\n", err)
			}
		}
		if usedFallback && verbose {
			fmt.Printf("[TRACE] seed: branch fallback to %s\n", finalBranch)
		}
		return seed, candidate.Source, nil
	}

	if !allowPrompt {
		return nil, "", errors.New("olaf-config.json not found; run interactively or create olaf-config.json")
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
		}, nil
	}
	// Support olaf-config.json style with registry-repo + branch
	var cfg struct {
		RegistryRepo string `json:"registry-repo"`
		Branch       string `json:"branch"`
	}
	if err := json.Unmarshal(b, &cfg); err == nil && strings.TrimSpace(cfg.RegistryRepo) != "" {
		ref, perr := util.ParseGitHubURL(strings.TrimSpace(cfg.RegistryRepo))
		if perr == nil && strings.TrimSpace(ref.Owner) != "" && strings.TrimSpace(ref.Repo) != "" {
			return &model.Seed{
				Organization: ref.Owner,
				Repo:         ref.Repo,
				Branch:       strings.TrimSpace(cfg.Branch),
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
