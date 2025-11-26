package main

import (
	"archive/tar"
	"archive/zip"
	"bufio"
	"compress/gzip"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	collx "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/collections"
	configx "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/config"
	githubx "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/githubx"
	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
	syncx "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/syncer"
	uix "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/ui"
	util "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/util"
)

// Global GitHub token for helper functions (set in main)
var ghTokenGlobal string

// Build info; values can be overridden via -ldflags at build time
var (
	buildVersion = "0.0.2"
	buildCommit  = ""
	buildDate    = ""
)

// ts returns an RFC3339 timestamp for log lines
func ts() string { return time.Now().Format(time.RFC3339) }

// coalesce returns a if non-empty, otherwise b
func coalesce(a, b string) string {
	if strings.TrimSpace(a) != "" {
		return a
	}
	return b
}

// handleSeed configures the registry repo/branch at the chosen scope(s)
func handleSeed(args []string) {
	fs := flag.NewFlagSet("seed", flag.ExitOnError)
	repoURL := fs.String("repo", "", "Registry repository URL (https://github.com/<org>/<repo>[@branch])")
	branch := fs.String("branch", "", "Registry branch (defaults to repo default branch)")
	local := fs.Bool("local", false, "Write olaf-config.json to current repository root")
	global := fs.Bool("global", false, "Write olaf-config.json to ~/.olaf-global")
	nonInteractive := fs.Bool("non-interactive", false, "Do not prompt; require --repo (and optional --branch)")
	help := fs.Bool("help", false, "Show help for seed")
	fs.Usage = func() {
		fmt.Fprintf(os.Stderr, "Usage: olaf seed [--local] [--global] [--repo <url>] [--branch <name>] [--non-interactive]\n")
		fs.PrintDefaults()
	}
	_ = fs.Parse(args)
	if *help {
		fs.Usage()
		return
	}

	if !*local && !*global {
		// default to local
		*local = true
	}

	// Resolve repo URL interactively if not provided
	if strings.TrimSpace(*repoURL) == "" {
		if *nonInteractive {
			fmt.Fprintln(os.Stderr, "seed: --repo is required in non-interactive mode")
			os.Exit(1)
		}
		reader := bufio.NewReader(os.Stdin)
		fmt.Print("Enter registry GitHub URL (e.g., https://github.com/Amadeus-xDLC/genai.olaf@main): ")
		s, _ := reader.ReadString('\n')
		*repoURL = strings.TrimSpace(s)
	}
	ref, err := util.ParseGitHubURL(*repoURL)
	if err != nil || strings.TrimSpace(ref.Owner) == "" || strings.TrimSpace(ref.Repo) == "" {
		fmt.Fprintf(os.Stderr, "invalid --repo URL: %v\n", err)
		os.Exit(1)
	}

	// Resolve branch: use flag if provided, else use branch from URL, else try API default, else 'main'
	effBranch := strings.TrimSpace(*branch)
	if effBranch == "" {
		// Check if branch was provided in URL
		if strings.TrimSpace(ref.Branch) != "" {
			effBranch = strings.TrimSpace(ref.Branch)
		} else {
			tok := util.ResolveToken(ghTokenGlobal)
			if b, e := apiGetDefaultBranch(model.RepoRef{Owner: ref.Owner, Repo: ref.Repo}, tok); e == nil && strings.TrimSpace(b) != "" {
				effBranch = strings.TrimSpace(b)
			} else {
				effBranch = "main"
			}
		}
	}

	// Prepare config JSON
	cfg := struct {
		RegistryRepo string `json:"registry-repo"`
		Branch       string `json:"branch"`
	}{RegistryRepo: fmt.Sprintf("https://github.com/%s/%s", ref.Owner, ref.Repo), Branch: effBranch}
	b, _ := json.MarshalIndent(cfg, "", "  ")

	// Write local scope
	if *local {
		base := "."
		if p, ok := util.FindFileUpwards(".git", 12); ok {
			base = filepath.Dir(p)
		}
		p := filepath.Join(base, "olaf-config.json")
		if err := os.WriteFile(p, b, 0o644); err != nil {
			fmt.Fprintf(os.Stderr, "write local config failed: %v\n", err)
			os.Exit(1)
		}
		fmt.Printf("seed: wrote %s (registry=%s branch=%s)\n", p, cfg.RegistryRepo, cfg.Branch)
	}
	// Write global scope
	if *global {
		home, herr := os.UserHomeDir()
		if herr != nil || strings.TrimSpace(home) == "" {
			fmt.Fprintln(os.Stderr, "cannot resolve user home directory for global config")
			os.Exit(1)
		}
		dir := filepath.Join(home, ".olaf-global")
		_ = os.MkdirAll(dir, 0o755)
		p := filepath.Join(dir, "olaf-config.json")
		if err := os.WriteFile(p, b, 0o644); err != nil {
			fmt.Fprintf(os.Stderr, "write global config failed: %v\n", err)
			os.Exit(1)
		}
		fmt.Printf("seed: wrote %s (registry=%s branch=%s)\n", p, cfg.RegistryRepo, cfg.Branch)
	}
}

// copyDirSelective copies src to dst skipping entries where skip(rel,isDir) returns true.
func copyDirSelective(src, dst string, skip func(rel string, isDir bool) bool) error {
	info, err := os.Stat(src)
	if err != nil {
		return err
	}
	if !info.IsDir() {
		return fmt.Errorf("source is not a directory: %s", src)
	}
	if err := os.MkdirAll(dst, 0o755); err != nil {
		return err
	}
	return filepath.WalkDir(src, func(p string, d os.DirEntry, err error) error {
		if err != nil {
			return err
		}
		rel, _ := filepath.Rel(src, p)
		rel = filepath.ToSlash(rel)
		if rel == "." {
			return nil
		}
		if skip != nil && skip(rel, d.IsDir()) {
			if d.IsDir() {
				return filepath.SkipDir
			}
			return nil
		}
		target := filepath.Join(dst, rel)
		if d.IsDir() {
			return os.MkdirAll(target, 0o755)
		}
		b, err := os.ReadFile(p)
		if err != nil {
			return err
		}
		if err := os.MkdirAll(filepath.Dir(target), 0o755); err != nil {
			return err
		}
		return os.WriteFile(target, b, 0o644)
	})
}

// copyCompetencyWithSkillsLocal copies competency manifest and referenced skills from detected bases
func copyCompetencyWithSkillsLocal(compID, compsBase, skillsSrcBase, compDstRoot, skillDstRoot string) error {
	manSrc := filepath.Join(compsBase, compID, "competency-manifest.json")
	b, err := os.ReadFile(manSrc)
	if err != nil {
		return fmt.Errorf("read manifest %s: %w", compID, err)
	}
	if err := os.MkdirAll(filepath.Join(compDstRoot, compID), 0o755); err != nil {
		return err
	}
	if err := os.WriteFile(filepath.Join(compDstRoot, compID, "competency-manifest.json"), b, 0o644); err != nil {
		return err
	}
	// parse to collect skills
	var manifest struct {
		BOM struct {
			EntryPoints []struct {
				Manifest string `json:"manifest"`
			} `json:"entry_points"`
		} `json:"bom"`
	}
	if err := json.Unmarshal(b, &manifest); err != nil {
		return err
	}
	for _, ep := range manifest.BOM.EntryPoints {
		p := strings.TrimPrefix(ep.Manifest, "/")
		if p == "" {
			continue
		}
		// allow optional 'core/' prefix in manifest paths
		if strings.HasPrefix(p, "core/") {
			p = strings.TrimPrefix(p, "core/")
		}
		dirRel := filepath.ToSlash(filepath.Dir(p))
		if !strings.HasPrefix(dirRel, "skills/") {
			continue
		}
		src := filepath.Join(skillsSrcBase, strings.TrimPrefix(dirRel, "skills/"))
		dst := filepath.Join(skillDstRoot, strings.TrimPrefix(dirRel, "skills/"))
		if err := copyDir(src, dst); err != nil {
			return err
		}
	}
	return nil
}

func copyDir(src, dst string) error {
	info, err := os.Stat(src)
	if err != nil {
		return err
	}
	if !info.IsDir() {
		return fmt.Errorf("source is not a directory: %s", src)
	}
	if err := os.MkdirAll(dst, 0o755); err != nil {
		return err
	}
	entries, err := os.ReadDir(src)
	if err != nil {
		return err
	}
	for _, e := range entries {
		s := filepath.Join(src, e.Name())
		d := filepath.Join(dst, e.Name())
		if e.IsDir() {
			if err := copyDir(s, d); err != nil {
				return err
			}
		} else {
			data, err := os.ReadFile(s)
			if err != nil {
				return err
			}
			if err := os.MkdirAll(filepath.Dir(d), 0o755); err != nil {
				return err
			}
			if err := os.WriteFile(d, data, 0o644); err != nil {
				return err
			}
		}
	}
	return nil
}

func createZipFromDir(root, zipPath string) error {
	f, err := os.Create(zipPath)
	if err != nil {
		return err
	}
	defer f.Close()
	zw := zip.NewWriter(f)
	defer zw.Close()
	return filepath.WalkDir(root, func(p string, d os.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if root == p {
			return nil
		}
		rel, _ := filepath.Rel(root, p)
		rel = filepath.ToSlash(rel)
		// exclude unwanted directories
		if strings.Contains(rel, "/.git/") || strings.HasPrefix(rel, ".git/") || strings.Contains(rel, "/node_modules/") || strings.HasPrefix(rel, "node_modules/") {
			if d.IsDir() {
				return filepath.SkipDir
			}
			return nil
		}
		if d.IsDir() {
			_, err := zw.Create(rel + "/")
			return err
		}
		w, err := zw.Create(rel)
		if err != nil {
			return err
		}
		r, err := os.Open(p)
		if err != nil {
			return err
		}
		defer r.Close()
		_, err = io.Copy(w, r)
		return err
	})
}

func createTarGzFromDir(root, tgzPath string) error {
	f, err := os.Create(tgzPath)
	if err != nil {
		return err
	}
	defer f.Close()
	gz := gzip.NewWriter(f)
	defer gz.Close()
	tw := tar.NewWriter(gz)
	defer tw.Close()
	return filepath.WalkDir(root, func(p string, d os.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if root == p {
			return nil
		}
		rel, _ := filepath.Rel(root, p)
		rel = filepath.ToSlash(rel)
		// exclude unwanted directories
		if strings.Contains(rel, "/.git/") || strings.HasPrefix(rel, ".git/") || strings.Contains(rel, "/node_modules/") || strings.HasPrefix(rel, "node_modules/") {
			if d.IsDir() {
				return filepath.SkipDir
			}
			return nil
		}
		info, err := os.Stat(p)
		if err != nil {
			return err
		}
		hdr, err := tar.FileInfoHeader(info, "")
		if err != nil {
			return err
		}
		hdr.Name = rel
		if err := tw.WriteHeader(hdr); err != nil {
			return err
		}
		if info.IsDir() {
			return nil
		}
		r, err := os.Open(p)
		if err != nil {
			return err
		}
		defer r.Close()
		_, err = io.Copy(tw, r)
		return err
	})
}

// parseGitRemote extracts host, owner, repo from a remote URL (https, ssh, ssh://)
func parseGitRemote(remote string) (string, string, string) {
	r := strings.TrimSpace(remote)
	r = strings.TrimSuffix(r, ".git")
	// scp-like: git@host:owner/repo
	if i := strings.Index(r, ":"); i != -1 && i > 0 && strings.Contains(r[:i], "@") {
		host := r[strings.Index(r, "@")+1 : i]
		rest := r[i+1:]
		parts := strings.SplitN(strings.TrimPrefix(rest, "/"), "/", 3)
		if len(parts) >= 2 {
			return host, parts[0], parts[1]
		}
	}
	// ssh://git@host/owner/repo or https://host/owner/repo
	if strings.HasPrefix(r, "ssh://") || strings.HasPrefix(r, "https://") || strings.HasPrefix(r, "http://") {
		// strip scheme
		s := r
		if j := strings.Index(s, "://"); j != -1 {
			s = s[j+3:]
		}
		// strip optional user@
		if k := strings.Index(s, "@"); k != -1 {
			s = s[k+1:]
		}
		// host + path
		parts := strings.SplitN(s, "/", 3)
		if len(parts) >= 3 {
			host := parts[0]
			owner := parts[1]
			repo := parts[2]
			return host, owner, repo
		}
	}
	return "", "", ""
}

func main() {
	// Support short alias -v for version at root before any parsing
	for _, a := range os.Args[1:] {
		if a == "-v" {
			v := buildVersion
			if strings.TrimSpace(buildCommit) != "" {
				v += " (" + buildCommit + ")"
			}
			if strings.TrimSpace(buildDate) != "" {
				v += " built " + buildDate
			}
			fmt.Println(v)
			return
		}
	}

	// Root-level --verbose support: do NOT strip from args so subcommands can parse it themselves.
	// We only support the special case `olaf --verbose` (no subcommand) below.
	globalVerbose := false

	// Subcommand dispatch (default: install)
	if len(os.Args) > 1 {
		a1 := os.Args[1]
		if a1 == "-h" || a1 == "--help" || a1 == "help" {
			printRootHelp()
			return
		}
		if a1 == "--version" {
			v := buildVersion
			if strings.TrimSpace(buildCommit) != "" {
				v += " (" + buildCommit + ")"
			}
			if strings.TrimSpace(buildDate) != "" {
				v += " built " + buildDate
			}
			fmt.Println(v)
			return
		}
		switch a1 {
		case "ls":
			handleLs(os.Args[2:])
			return
		case "bundle":
			handleBundle(os.Args[2:])
			return
		case "bundle-v2":
			handleBundleV2(os.Args[2:])
			return
		case "seed":
			handleSeed(os.Args[2:])
			return
		case "distribute":
			handleDistribute(os.Args[2:])
			return
		case "install":
			// Shift args so the global flag package sees only install flags
			os.Args = append([]string{os.Args[0]}, os.Args[2:]...)
			flag.CommandLine = flag.NewFlagSet(os.Args[0], flag.ExitOnError)
			flag.Usage = func() {
				fmt.Fprintln(os.Stderr, "Usage: olaf install [flags]")
				flag.PrintDefaults()
			}
		case "--verbose":
			// Allow `olaf --verbose` to behave like `olaf install --verbose`
			globalVerbose = true
			os.Args = append([]string{os.Args[0]}, os.Args[2:]...)
			flag.CommandLine = flag.NewFlagSet(os.Args[0], flag.ExitOnError)
			flag.Usage = func() {
				fmt.Fprintln(os.Stderr, "Usage: olaf install [flags]")
				flag.PrintDefaults()
			}
		default:
			// Unknown subcommand; show root help
			fmt.Fprintf(os.Stderr, "Unknown command: %s\n\n", a1)
			printRootHelp()
			return
		}
	} else {
		// No subcommand: default to install usage/help
		flag.Usage = func() {
			fmt.Fprintln(os.Stderr, "Usage: olaf install [flags]")
			flag.PrintDefaults()
		}
	}

	versionFlag := flag.Bool("version", false, "Print version and exit")
	configPathFlag := flag.String("config", "", "Path to olaf-config.json")
	registryRepo := flag.String("registry-repo", "", "Primary registry repository URL")
	ossURL := flag.String("oss-url", "", "OSS GitHub repository URL to use as fallback")
	branchFlag := flag.String("branch", "", "Git branch to use for the primary registry repo (requires --registry-repo)")
	selectFlag := flag.String("select", "", "Comma-separated collection IDs to select (non-interactive)")
	nonInteractive := flag.Bool("non-interactive", false, "Non-interactive mode (requires --select)")
	dryRun := flag.Bool("dry-run", false, "Do not modify local files; just print the plan")
	verbose := flag.Bool("verbose", false, "Verbose logging")
	tokenFlag := flag.String("token", "", "GitHub token (overrides GITHUB_TOKEN/GH_TOKEN)")
	remoteOnly := flag.Bool("remote-only", true, "Remote-only mode (default). Use --allow-local to enable local fallbacks")
	allowLocal := flag.Bool("allow-local", false, "Allow local fallbacks (overrides --remote-only)")
	multiFlag := flag.Bool("multi", false, "Install across multiple repos under current tree (interactive if multiple repos detected)")
	forceFlag := flag.Bool("force", false, "Force update even if .olaf already exists in target repos")
	workersFlag := flag.Int("workers", 5, "Number of parallel workers for downloads (default: 5)")
	flag.Parse()

	registryFlagMeta := flag.Lookup("registry-repo")
	branchFlagMeta := flag.Lookup("branch")
	registryFlagProvided := registryFlagMeta != nil && registryFlagMeta.Value.String() != registryFlagMeta.DefValue
	branchFlagProvided := branchFlagMeta != nil && branchFlagMeta.Value.String() != branchFlagMeta.DefValue

	// Apply root-level verbose to subcommand flags
	if globalVerbose {
		*verbose = true
	}

	// Handle --version early and exit
	if *versionFlag {
		v := buildVersion
		if strings.TrimSpace(buildCommit) != "" {
			v += " (" + buildCommit + ")"
		}
		if strings.TrimSpace(buildDate) != "" {
			v += " built " + buildDate
		}
		fmt.Println(v)
		return
	}

	// Environment checks
	// 1) Ensure Git CLI is available
	if gp, err := exec.LookPath("git"); err != nil {
		fmt.Fprintln(os.Stderr, "git is not installed or not in PATH. Please install from https://git-scm.com/downloads and ensure 'git' is in your PATH.")
		os.Exit(1)
	} else if *verbose {
		fmt.Printf("[%s] [TRACE] env: git found at %s\n", ts(), gp)
	}
	// 2) Ensure GH CLI is available
	if hp, err := exec.LookPath("gh"); err != nil {
		fmt.Fprintln(os.Stderr, "gh CLI not found. Please install from https://cli.github.com/ and ensure 'gh' is in your PATH.")
		os.Exit(1)
	} else if *verbose {
		fmt.Printf("[%s] [TRACE] env: gh found at %s\n", ts(), hp)
	}
	// 3) Ensure Python >= 3.12 is available
	checkPython := func() (string, string) {
		// Try common commands on Windows
		candidates := [][]string{
			{"py", "-3.12", "-V"},
			{"python", "--version"},
			{"python3", "--version"},
		}
		for _, cmd := range candidates {
			path, err := exec.LookPath(cmd[0])
			if err != nil {
				continue
			}
			out, err := exec.Command(cmd[0], cmd[1:]...).CombinedOutput()
			if err != nil {
				continue
			}
			ver := strings.TrimSpace(string(out))
			// ver like: "Python 3.12.1"
			fields := strings.Fields(ver)
			if len(fields) >= 2 {
				return path, fields[1]
			}
		}
		return "", ""
	}
	pyPath, pyVer := checkPython()
	parseVer := func(s string) (int, int) {
		s = strings.TrimSpace(s)
		parts := strings.SplitN(s, ".", 3)
		if len(parts) < 2 {
			return 0, 0
		}
		maj := 0
		min := 0
		fmt.Sscanf(parts[0], "%d", &maj)
		fmt.Sscanf(parts[1], "%d", &min)
		return maj, min
	}
	if *verbose && pyPath != "" && pyVer != "" {
		fmt.Printf("[%s] [TRACE] env: python detected %s at %s\n", ts(), pyVer, pyPath)
	}
	if pyPath == "" || pyVer == "" {
		fmt.Fprintln(os.Stderr, "Python 3.12+ not found. Please install Python from https://www.python.org/downloads/ and ensure it's in PATH.")
		os.Exit(1)
	} else {
		maj, min := parseVer(pyVer)
		if maj < 3 || (maj == 3 && min < 12) {
			fmt.Fprintf(os.Stderr, "Python >= 3.12 required, detected %s at %s\n", pyVer, pyPath)
			os.Exit(1)
		}
	}

	// 4) Check if we are inside a git repo by walking upwards to root
	forceGlobal := false
	if p, ok := util.FindFileUpwards(".git", 32); ok {
		if *verbose {
			fmt.Printf("[%s] [TRACE] repo: .git found at %s\n", ts(), p)
		}
		// Repo exists somewhere above; proceed (anchoring later will chdir)
		_ = p
	} else {
		if *verbose {
			fmt.Printf("[%s] [TRACE] repo: no .git found upwards from current directory\n", ts())
		}
		// No repo anywhere up to root
		if *nonInteractive {
			util.Fatal("No Git repository detected in this path. Run inside a repo or run interactively to install globally to ~/.olaf-global.")
		}
		fmt.Print("No Git repository detected in this path. Install OLAF globally to ~/.olaf-global? [y/N]: ")
		reader := bufio.NewReader(os.Stdin)
		ans, _ := reader.ReadString('\n')
		ans = strings.TrimSpace(strings.ToLower(ans))
		if ans == "y" || ans == "yes" {
			forceGlobal = true
		} else {
			fmt.Println("Aborting.")
			return
		}
	}

	// Resolve primary registry
	var effRegistry string
	var effBranch string
	var effOSS string
	{
		// Load config with precedence (CLI > config file). We probe config file paths after anchoring.
		type fileConfig struct {
			RegistryRepo string `json:"registry-repo"`
			Branch       string `json:"branch"`
			OSS          string `json:"oss-url"`
		}
		var cfg fileConfig
		// Determine config path: explicit flag first; else look in repo root and global paths, supporting legacy olaf-seed.json
		// Note: cwd captured above; baseRoot may have been applied by now.
		var configPath string
		if strings.TrimSpace(*configPathFlag) != "" {
			configPath = strings.TrimSpace(*configPathFlag)
		}
		// Build candidate list in order of precedence
		if configPath == "" {
			var candidates []string
			// Local (repo root / current dir)
			candidates = append(candidates, filepath.Join(".", "olaf-config.json"))
			candidates = append(candidates, filepath.Join(".", "olaf-seed.json"))
			// Global (~/.olaf-global)
			if home, err := os.UserHomeDir(); err == nil && strings.TrimSpace(home) != "" {
				g := filepath.Join(home, ".olaf-global")
				candidates = append(candidates, filepath.Join(g, "olaf-config.json"))
				candidates = append(candidates, filepath.Join(g, "olaf-seed.json"))
			}
			for _, cand := range candidates {
				if _, err := os.Stat(cand); err == nil {
					configPath = cand
					break
				}
			}
		}
		if configPath != "" {
			if b, err := os.ReadFile(configPath); err == nil {
				_ = json.Unmarshal(b, &cfg)
				if *verbose {
					fmt.Printf("[%s] [TRACE] config: loaded %s\n", ts(), configPath)
				}
			} else if *verbose {
				fmt.Printf("[%s] [TRACE] config: failed to read %s (%v)\n", ts(), configPath, err)
			}
		} else if *verbose {
			fmt.Printf("[%s] [TRACE] config: no config file found (using flags/defaults)\n", ts())
		}

		// Effective values with precedence: CLI > config > defaults
		effRegistry = strings.TrimSpace(*registryRepo)
		if effRegistry == "" && strings.TrimSpace(cfg.RegistryRepo) != "" {
			effRegistry = strings.TrimSpace(cfg.RegistryRepo)
		}
		effBranch = strings.TrimSpace(*branchFlag)
		if effBranch == "" && strings.TrimSpace(cfg.Branch) != "" {
			effBranch = strings.TrimSpace(cfg.Branch)
		}
		effOSS = strings.TrimSpace(*ossURL)
		if effOSS == "" && strings.TrimSpace(cfg.OSS) != "" {
			effOSS = strings.TrimSpace(cfg.OSS)
		}
		if effOSS == "" {
			effOSS = strings.TrimSpace(configx.DefaultOSS)
			if *verbose && effOSS != "" {
				fmt.Printf("[%s] [TRACE] oss-url: defaulting to %s\n", ts(), effOSS)
			}
		}

		// Validate registry-repo if provided: must be http(s) GitHub URL
		if effRegistry != "" {
			if strings.HasPrefix(strings.ToLower(effRegistry), "http://") || strings.HasPrefix(strings.ToLower(effRegistry), "https://") {
				if _, err := util.ParseGitHubURL(effRegistry); err != nil {
					util.Fatal(fmt.Sprintf("invalid --registry-repo URL: %v", err))
				}
			} else {
				util.Fatal("--registry-repo must be an http(s) GitHub repo URL (local paths not yet supported)")
			}
		}
		if branchFlagProvided && strings.TrimSpace(effRegistry) == "" {
			util.Fatal("--branch requires --registry-repo")
		}
	}

	primary := model.RepoRef{}
	if strings.TrimSpace(effRegistry) != "" {
		ref, perr := util.ParseGitHubURL(effRegistry)
		util.MustNoErr(perr)
		primary = ref
		if strings.TrimSpace(effBranch) != "" {
			primary.Branch = strings.TrimSpace(effBranch)
		}
	}
	// Seed prompt defaults: use primary if provided; else a minimal valid placeholder
	promptDefaults := model.Seed{Organization: "x", Repo: "y", Branch: "main"}
	if primary.Owner != "" && primary.Repo != "" {
		promptDefaults = model.Seed{Organization: primary.Owner, Repo: primary.Repo, Branch: coalesce(primary.Branch, "main")}
	} else if strings.TrimSpace(*ossURL) != "" {
		if ref, oerr := util.ParseGitHubURL(*ossURL); oerr == nil {
			promptDefaults = model.Seed{Organization: ref.Owner, Repo: ref.Repo, Branch: coalesce(ref.Branch, "main")}
		}
	}
	if registryFlagProvided {
		if ref, perr := util.ParseGitHubURL(strings.TrimSpace(*registryRepo)); perr == nil {
			promptDefaults.Organization = ref.Owner
			promptDefaults.Repo = ref.Repo
			if strings.TrimSpace(ref.Branch) != "" {
				promptDefaults.Branch = strings.TrimSpace(ref.Branch)
			}
		}
	}
	if branchFlagProvided && strings.TrimSpace(*branchFlag) != "" {
		promptDefaults.Branch = strings.TrimSpace(*branchFlag)
	}
	if promptDefaults.Branch == "" {
		promptDefaults.Branch = "main"
	}

	var (
		resolvedSeed *model.Seed
		seedSource   string
	)

	if *verbose {
		fmt.Printf("Primary: %s/%s\n", primary.Owner, primary.Repo)
	}

	// Resolve auth token (flag > env)
	ghToken := util.ResolveToken(*tokenFlag)
	// Try to obtain GitHub token from `gh auth token` if none provided via flag/env
	if strings.TrimSpace(ghToken) == "" {
		if out, err := exec.Command("gh", "auth", "token").CombinedOutput(); err == nil {
			tok := strings.TrimSpace(string(out))
			if tok != "" {
				ghToken = tok
				ghTokenGlobal = tok
				if *verbose {
					fmt.Printf("[%s] [TRACE] token: obtained from gh auth token (length=%d)\n", ts(), len(tok))
				}
			}
		} else if *verbose {
			fmt.Printf("[%s] [TRACE] token: gh auth token failed: %v\n", ts(), err)
		}
	}
	ghTokenGlobal = ghToken
	// Effective local usage (allow-local wins; remote-only=false also enables local for backward compatibility)
	useLocal := *allowLocal || !*remoteOnly
	if *verbose {
		tstate := "absent"
		if strings.TrimSpace(ghToken) != "" {
			tstate = "present"
		}
		fmt.Printf("[%s] [TRACE] flags: verbose=%v dry-run=%v remote-only=%v allow-local=%v non-interactive=%v\n", ts(), *verbose, *dryRun, *remoteOnly, *allowLocal, *nonInteractive)
		if strings.TrimSpace(effRegistry) != "" {
			fmt.Printf("[%s] [TRACE] registry-repo: %s\n", ts(), strings.TrimSpace(effRegistry))
		}
		if strings.TrimSpace(effBranch) != "" {
			fmt.Printf("[%s] [TRACE] branch: %s\n", ts(), strings.TrimSpace(effBranch))
		}
		fmt.Printf("[%s] [TRACE] token: %s\n", ts(), tstate)
	}

	// Anchor all relative paths to repository root (directory containing .git) unless global mode
	cwd, _ := os.Getwd()
	baseRoot := cwd
	var gitPath string
	if !forceGlobal {
		if p, ok := util.FindFileUpwards(".git", 12); ok {
			baseRoot = filepath.Dir(p)
			gitPath = p
			if *verbose {
				fmt.Printf("[%s] [TRACE] paths: found .git at %s -> baseRoot=%s\n", ts(), gitPath, baseRoot)
			}
		} else {
			if *verbose {
				fmt.Printf("[%s] [TRACE] paths: .git not found upwards from %s\n", ts(), cwd)
			}
			// Conservative fallback: if running in scripts/olaf, anchor two levels up
			scriptsOlaf := filepath.Join("scripts", "olaf")
			if strings.HasSuffix(strings.ReplaceAll(cwd, "\\", "/"), strings.ReplaceAll(scriptsOlaf, "\\", "/")) {
				baseRoot = filepath.Dir(filepath.Dir(cwd))
				if *verbose {
					fmt.Printf("[%s] [TRACE] paths: fallback anchor up2 from %s -> %s\n", ts(), cwd, baseRoot)
				}
			} else {
				// Try anchoring based on the executable's directory (commonly scripts/olaf)
				if exep, eerr := os.Executable(); eerr == nil {
					exedir := filepath.Dir(exep)
					cand := filepath.Dir(filepath.Dir(exedir))
					baseRoot = cand
					if *verbose {
						fmt.Printf("[%s] [TRACE] paths: fallback anchor via exe up2 from %s -> %s (exe=%s)\n", ts(), exedir, baseRoot, exep)
					}
				} else if *verbose {
					fmt.Printf("[%s] [TRACE] paths: unable to resolve repo root from %s (exe lookup failed: %v)\n", ts(), cwd, eerr)
				}
			}
		}
		if baseRoot == cwd {
			norm := strings.ReplaceAll(cwd, "\\", "/")
			if strings.Contains(norm, "/scripts/olaf") {
				cand := filepath.Dir(filepath.Dir(cwd))
				if _, err := os.Stat(filepath.Join(cand, ".git")); err == nil {
					if *verbose {
						fmt.Printf("[%s] [TRACE] paths: forced anchor via scripts/olaf -> %s\n", ts(), cand)
					}
					baseRoot = cand
				}
			}
		}
		if baseRoot != cwd {
			if *verbose {
				fmt.Printf("[%s] [TRACE] paths: anchoring to repo root: %s (was %s) [git=%s]\n", ts(), baseRoot, cwd, gitPath)
			}
			util.MustNoErr(os.Chdir(baseRoot))
		}
		if *verbose {
			if cur, err := os.Getwd(); err == nil {
				fmt.Printf("[%s] [TRACE] paths: cwd=%s\n", ts(), cur)
			}
		}
	}

	var err error
	resolvedSeed, seedSource, err = configx.ResolveSeed(promptDefaults, ghTokenGlobal, *verbose, !*nonInteractive)
	if err != nil {
		if errors.Is(err, configx.ErrSeedPromptAborted) {
			fmt.Println("Seed configuration aborted.")
			return
		}
		util.Fatal(err.Error())
	}
	if resolvedSeed != nil {
		primary.Owner = resolvedSeed.Organization
		primary.Repo = resolvedSeed.Repo
		primary.Branch = resolvedSeed.Branch
		if *verbose {
			fmt.Printf("[%s] [TRACE] seed: using %s/%s@%s (source=%s)\n", ts(), primary.Owner, primary.Repo, primary.Branch, seedSource)
		}
	}

	// Multi-repo discovery (limit depth to 4)
	discoverGitRepos := func(root string, maxDepth int) []string {
		var repos []string
		rootAbs, _ := filepath.Abs(root)
		filepath.WalkDir(root, func(p string, d os.DirEntry, err error) error {
			if err != nil {
				return nil
			}
			// depth limit
			rel, _ := filepath.Rel(root, p)
			if rel != "." {
				depth := len(strings.Split(strings.ReplaceAll(rel, "\\", "/"), "/"))
				if depth > maxDepth {
					return filepath.SkipDir
				}
			}
			if d.IsDir() && strings.EqualFold(d.Name(), ".git") {
				repoRoot := filepath.Dir(p)
				// skip nested .git within .git
				if strings.Contains(strings.ReplaceAll(repoRoot, "\\", "/"), "/.git/") {
					return filepath.SkipDir
				}
				abs, _ := filepath.Abs(repoRoot)
				// avoid duplicates and ensure not the .git dir itself
				if abs != rootAbs {
					repos = append(repos, abs)
				}
				return filepath.SkipDir
			}
			return nil
		})
		sort.Strings(repos)
		return repos
	}

	// Decide multi-mode
	multiMode := false
	targets := []string{}
	discovered := discoverGitRepos(baseRoot, 4)
	if *multiFlag || forceGlobal {
		multiMode = true
		targets = discovered
	} else if len(discovered) > 0 && !*nonInteractive {
		fmt.Printf("Detected %d Git repos under %s. Enable multi-repo installation? [y/N]: ", len(discovered), baseRoot)
		reader := bufio.NewReader(os.Stdin)
		ans, _ := reader.ReadString('\n')
		ans = strings.TrimSpace(strings.ToLower(ans))
		if ans == "y" || ans == "yes" {
			multiMode = true
			targets = discovered
		}
	}

	// Collections discovery will not depend on registry here; we probe primary directly then OSS fallback.

	// Decide collections sources per policy:
	// 1) Try PRIMARY via API for collections file once. If API probe fails, skip PRIMARY entirely.
	// 2) Then try OSS fallback only. No other repos.
	repos := []model.RepoRef{}
	ossRef, ossErr := util.ParseGitHubURL(effOSS)
	if ossErr != nil && *verbose {
		fmt.Printf("[%s] [TRACE] fallback: invalid --oss-url; OSS fallback disabled (%v)\n", ts(), ossErr)
	}
	// API probe for primary collections file
	{
		collectionsPath := configx.CollectionsRelPath
		if strings.TrimSpace(primary.Branch) != "" && strings.TrimSpace(ghToken) != "" {
			if *verbose {
				fmt.Printf("[trace] collections: API %s/%s@%s path=%s\n", primary.Owner, primary.Repo, primary.Branch, collectionsPath)
			}
			if b, apiErr := githubx.GetRaw(githubx.Repo{Owner: primary.Owner, Name: primary.Repo}, collectionsPath, primary.Branch, ghToken); apiErr == nil && len(b) > 0 {
				// Keep primary as first source
				repos = append(repos, primary)
			} else if *verbose {
				if apiErr != nil {
					fmt.Printf("[trace] collections: API miss %s/%s@%s (%v)\n", primary.Owner, primary.Repo, primary.Branch, apiErr)
				} else {
					fmt.Printf("[trace] collections: API miss %s/%s@%s (empty content)\n", primary.Owner, primary.Repo, primary.Branch)
				}
				fmt.Printf("[%s] [TRACE] collections: skipping PRIMARY after API miss\n", ts())
			}
		} else if *verbose {
			fmt.Printf("[trace] collections: skip API probe for primary (missing branch/token)\n")
		}
	}
	// Try to read registry from primary and add secondary repos
	if *verbose {
		fmt.Printf("[%s] [TRACE] registry: attempting to fetch from primary\n", ts())
	}
	if reg, regErr := fetchRegistry(primary, ghToken, useLocal, *verbose, false); regErr == nil {
		if *verbose {
			fmt.Printf("[%s] [TRACE] registry: fetched OK, secondary-repos count=%d\n", ts(), len(reg.SecondaryRepos))
		}
		if len(reg.SecondaryRepos) > 0 {
			for _, secRepo := range reg.SecondaryRepos {
				if *verbose {
					fmt.Printf("[%s] [TRACE] registry: parsing secondary repo '%s'\n", ts(), secRepo)
				}
				if secRef, parseErr := util.ParseGitHubURL(secRepo); parseErr == nil {
					if *verbose {
						fmt.Printf("[%s] [TRACE] registry: parsed as %s/%s@%s\n", ts(), secRef.Owner, secRef.Repo, secRef.Branch)
					}
					// Avoid duplicates (check owner, repo, AND branch)
					isDuplicate := false
					for _, existing := range repos {
						if existing.Owner == secRef.Owner && existing.Repo == secRef.Repo && existing.Branch == secRef.Branch {
							isDuplicate = true
							if *verbose {
								fmt.Printf("[%s] [TRACE] registry: skip duplicate %s/%s@%s\n", ts(), secRef.Owner, secRef.Repo, secRef.Branch)
							}
							break
						}
					}
					if !isDuplicate {
						repos = append(repos, secRef)
						if *verbose {
							fmt.Printf("[%s] [TRACE] registry: added secondary repo %s/%s@%s\n", ts(), secRef.Owner, secRef.Repo, secRef.Branch)
						}
					}
				} else if *verbose {
					fmt.Printf("[%s] [TRACE] registry: invalid secondary repo '%s' (%v)\n", ts(), secRepo, parseErr)
				}
			}
		}
	} else if *verbose {
		if regErr != nil {
			fmt.Printf("[%s] [TRACE] registry: fetch failed (%v)\n", ts(), regErr)
		}
	}
	// Append OSS fallback only
	if ossErr == nil {
		if len(repos) == 0 || !util.SameRepo(repos[len(repos)-1], ossRef) {
			repos = append(repos, ossRef)
			if *verbose {
				fmt.Printf("[%s] [TRACE] fallback: using OSS repo %s/%s@%s after primary probe\n", ts(), ossRef.Owner, ossRef.Repo, strings.TrimSpace(ossRef.Branch))
			}
		}
	}

	// Resolve branch for each repo (use API default when token present)
	for i := range repos {
		if strings.TrimSpace(repos[i].Branch) != "" {
			if *verbose {
				fmt.Printf("[%s] [TRACE] branch: %s/%s -> %s (preset)\n", ts(), repos[i].Owner, repos[i].Repo, repos[i].Branch)
			}
			continue
		}
		branch := ""
		method := ""
		if ghToken != "" {
			if b, derr := apiGetDefaultBranch(repos[i], ghToken); derr == nil && b != "" {
				branch = b
				method = "api"
			} else if *verbose {
				fmt.Printf("[%s] [TRACE] branch: %s/%s api miss: %v\n", ts(), repos[i].Owner, repos[i].Repo, derr)
			}
		}
		if branch == "" {
			branch = util.ResolveDefaultBranch(repos[i])
			if method == "" {
				method = "probe"
			}
		}
		repos[i].Branch = branch
		if *verbose {
			fmt.Printf("[%s] [TRACE] branch: %s/%s -> %s (%s)\n", ts(), repos[i].Owner, repos[i].Repo, branch, method)
		}
	}

	// Fetch collections with precedence (token-aware)
	localFallback := ""
	if useLocal {
		if p, ok := util.FindFileUpwards(configx.CollectionsRelPath, 6); ok {
			localFallback = p
		}
	}
	// map RepoRef -> collections.RepoRef for resolver
	crepos := make([]collx.RepoRef, 0, len(repos))
	for _, rr := range repos {
		crepos = append(crepos, collx.RepoRef{Owner: rr.Owner, Repo: rr.Repo, Branch: rr.Branch})
	}
	// Do not force the primary seed branch onto other repos; let per-repo branches resolve
	orderedC, byRepoC, err := collx.Resolve(crepos, ghToken, localFallback, *verbose, "")
	if err != nil {
		util.Fatal(err.Error())
	}
	// Convert back to local types
	ordered := map[string]model.Collection{}
	byRepo := map[string]model.RepoRef{}
	for id, c := range orderedC {
		ordered[id] = model.Collection{ID: c.ID, Name: c.Name, Description: c.Description, Competencies: c.Competencies}
	}
	for id, r := range byRepoC {
		byRepo[id] = model.RepoRef{Owner: r.Owner, Repo: r.Repo, Branch: r.Branch}
	}
	if len(ordered) == 0 {
		util.Fatal("No collections discovered from any repo")
	}

	// Create synthetic "global" collection that aggregates all competencies from all repos
	// This discovers all unique competencies across all collections from all repos
	globalCompetenciesSet := map[string]bool{}
	for _, c := range ordered {
		for _, comp := range c.Competencies {
			globalCompetenciesSet[comp] = true
		}
	}
	globalCompetencies := make([]string, 0, len(globalCompetenciesSet))
	for comp := range globalCompetenciesSet {
		globalCompetencies = append(globalCompetencies, comp)
	}
	sort.Strings(globalCompetencies)

	// Add "global" collection
	ordered["global"] = model.Collection{
		ID:           "global",
		Name:         "Global - All Competencies from All Repos",
		Description:  "Aggregated collection of all competencies discovered across all repositories",
		Competencies: globalCompetencies,
	}
	byRepo["global"] = repos[0] // Use first repo (primary) with resolved branch

	if *verbose {
		fmt.Printf("[%s] [TRACE] synthetic 'global' collection created with %d competencies from all repos\n", ts(), len(globalCompetencies))
	}

	// Selection
	selected := []string{}
	if *nonInteractive {
		if strings.TrimSpace(*selectFlag) == "" {
			util.Fatal("--non-interactive requires --select with at least one collection ID or name")
		}
		for _, id := range uix.SplitCSV(*selectFlag) {
			id = strings.TrimSpace(id)
			found := false
			for cid, c := range ordered {
				if strings.ToLower(cid) == strings.ToLower(id) || strings.ToLower(c.Name) == strings.ToLower(id) {
					selected = append(selected, cid)
					found = true
					break
				}
			}
			if !found {
				util.Fatal(fmt.Sprintf("Unknown collection id or name: %s", id))
			}
		}
	} else {
		// convert to UI model
		orderedUI := map[string]uix.Collection{}
		for id, c := range ordered {
			src := byRepo[id]
			source := fmt.Sprintf("%s/%s@%s", src.Owner, src.Repo, src.Branch)
			// For synthetic 'global', do not attribute to a specific repo
			if id == "global" {
				if useLocal {
					source = "local/custom@"
				} else {
					source = "synthetic@"
				}
			}
			orderedUI[id] = uix.Collection{ID: c.ID, Name: c.Name, Source: source}
		}
		selected = uix.PromptSelect(orderedUI)
	}
	if len(selected) == 0 {
		util.Fatal("You must select at least one collection")
	}

	// Plan
	fmt.Println("\nPlan:")
	for _, id := range selected {
		src := byRepo[id]
		fmt.Printf("- %s from %s/%s (%s)\n", id, src.Owner, src.Repo, src.Branch)
	}
	if multiMode {
		fmt.Println("\nTargets:")
		for _, rp := range targets {
			status := "install"
			if _, err := os.Stat(filepath.Join(rp, ".olaf")); err == nil {
				if *forceFlag {
					status = "update (forced)"
				} else {
					status = "skip (.olaf present)"
				}
			}
			fmt.Printf("- %s [%s]\n", rp, status)
		}
	}

	if *dryRun {
		fmt.Println("\nDry-run mode: skipping downloads and local updates.")
		return
	}

	// Determine if local sources are available for fallback
	// Local fallback when:
	// - --allow-local is set (useLocal=true)
	// - and local core exists in the working repo
	localRefPath := filepath.Join("core", "reference")
	localCompsPath := filepath.Join("core", "competencies")
	localRefExists := false
	localCompsExists := false
	if useLocal {
		if _, err := os.Stat(localRefPath); err == nil {
			localRefExists = true
		}
		if _, err := os.Stat(localCompsPath); err == nil {
			localCompsExists = true
		}
	}
	if *verbose {
		fmt.Printf("[%s] [TRACE] local-available: ref=%v comps=%v\n", ts(), localRefExists, localCompsExists)
	}
	usedLocalRef := false
	usedLocalComp := false

	// Downloads and local updates (atomic via cache-then-swap)
	// 1) Prepare tmp dirs
	tmpRef := filepath.Join(".olaf", ".tmp-reference")
	tmpComps := filepath.Join(".olaf", ".tmp-competencies")
	_ = os.RemoveAll(tmpRef)
	_ = os.RemoveAll(tmpComps)
	util.MustNoErr(os.MkdirAll(tmpRef, 0o755))
	util.MustNoErr(os.MkdirAll(tmpComps, 0o755))
	defer os.RemoveAll(tmpRef)
	defer os.RemoveAll(tmpComps)
	util.MustNoErr(os.MkdirAll(".github/prompts", 0o755))
	util.MustNoErr(os.MkdirAll(".windsurf/workflows", 0o755))
	if *verbose {
		aref, _ := filepath.Abs(filepath.Join(".olaf", "core", "reference"))
		acomps, _ := filepath.Abs(filepath.Join(".olaf", "core", "competencies"))
		atmpRef, _ := filepath.Abs(tmpRef)
		atmpComps, _ := filepath.Abs(tmpComps)
		fmt.Printf("[%s] [TRACE] paths: tmpRef=%s tmpComps=%s\n", ts(), atmpRef, atmpComps)
		fmt.Printf("[%s] [TRACE] paths: finalRef=%s finalComps=%s\n", ts(), aref, acomps)
	}

	// Attempt bundle-based installation to ~/.olaf-global to reduce API calls
	// Strategy: for each repo (in precedence), compute cache name bundle-<owner__repo__branch>.<zip|tar.gz>.
	// If cached, reuse. Else download from .olaf/bundles/olaf.bundle.<ext>, save to cache, then extract.
	bundled := false
	if !*dryRun {
		home, _ := os.UserHomeDir()
		globalDir := filepath.Join(home, ".olaf-global")
		_ = os.MkdirAll(globalDir, 0o755)
		ext := "tar.gz"
		if runtime.GOOS == "windows" {
			ext = "zip"
		}
		
		// Use manifest-based bundle management instead of old cache logic
		experimental := resolvedSeed != nil && resolvedSeed.Experimental
		bundleFiles, err := downloadBundlesUsingManifest(repos, ext, globalDir, ghToken, experimental, *verbose)
		if err != nil {
			if *verbose {
				fmt.Printf("[%s] [TRACE] bundle: manifest-based download failed: %v, falling back to old method\n", ts(), err)
			}
			// Fall back to old logic if manifest fails
			bundleFiles = []string{}
		}
		
		if len(bundleFiles) > 0 {
			// Extract bundles in REVERSE order (highest index = highest priority = applies last)
			for i := len(bundleFiles) - 1; i >= 0; i-- {
				bundlePath := bundleFiles[i]
				if *verbose {
					fmt.Printf("[%s] [TRACE] bundle: extracting priority %d: %s\n", ts(), i+1, bundlePath)
				}
				if ext == "zip" {
					if err := extractZip(bundlePath, globalDir); err == nil {
						bundled = true
					} else if *verbose {
						fmt.Printf("[%s] [TRACE] bundle: zip extract error: %v\n", ts(), err)
					}
				} else {
					if err := extractTarGz(bundlePath, globalDir); err == nil {
						bundled = true
					} else if *verbose {
						fmt.Printf("[%s] [TRACE] bundle: targz extract error: %v\n", ts(), err)
					}
				}
			}
		} else {
			// Download and save bundles with -1, -2, ... suffix
			bundleFiles := []string{}
			for idx, rr := range repos {
				rel, err := findLatestBundle(githubx.Repo{Owner: rr.Owner, Name: rr.Repo}, rr.Branch, ext, ghToken)
				if err != nil {
					if *verbose {
						fmt.Printf("[%s] [TRACE] bundle: could not find latest bundle %s/%s@%s (%v), trying fallback\n", ts(), rr.Owner, rr.Repo, rr.Branch, err)
					}
					rel = path.Join(".olaf", "bundles", fmt.Sprintf("olaf.bundle.%s", ext))
				}
				if *verbose {
					fmt.Printf("[%s] [TRACE] bundle: try remote %s/%s@%s path=%s\n", ts(), rr.Owner, rr.Repo, rr.Branch, rel)
				}
				if b, err := githubx.GetRaw(githubx.Repo{Owner: rr.Owner, Name: rr.Repo}, rel, rr.Branch, ghToken); err == nil && len(b) > 0 {
					// Save to cache with suffix
					cacheName := fmt.Sprintf("bundle-%s__%s__%s-%d.%s", rr.Owner, rr.Repo, rr.Branch, idx+1, ext)
					cachePath := filepath.Join(globalDir, cacheName)
					tmpPath := cachePath + ".tmp"
					if werr := os.WriteFile(tmpPath, b, 0o644); werr == nil {
						_ = os.Rename(tmpPath, cachePath)
						if *verbose {
							fmt.Printf("[%s] [TRACE] bundle: downloaded and cached %s (%d bytes)\n", ts(), cachePath, len(b))
						}
						bundleFiles = append(bundleFiles, cachePath)
					} else if *verbose {
						fmt.Printf("[%s] [TRACE] bundle: write cache failed %s: %v\n", ts(), tmpPath, werr)
					}
				} else if *verbose {
					fmt.Printf("[%s] [TRACE] bundle: remote miss %s/%s@%s (%v)\n", ts(), rr.Owner, rr.Repo, rr.Branch, err)
				}
			}

			// Extract/apply bundles in REVERSE order (highest index = highest priority = applies last)
			for i := len(bundleFiles) - 1; i >= 0; i-- {
				bundlePath := bundleFiles[i]
				if *verbose {
					fmt.Printf("[%s] [TRACE] bundle: extracting priority %d: %s\n", ts(), i+1, bundlePath)
				}
				if ext == "zip" {
					if err := extractZip(bundlePath, globalDir); err == nil {
						bundled = true
						if *verbose {
							fmt.Printf("[%s] [TRACE] bundle: extracted %s\n", ts(), bundlePath)
						}
					} else if *verbose {
						fmt.Printf("[%s] [TRACE] bundle: zip extract error: %v\n", ts(), err)
					}
				} else {
					if err := extractTarGz(bundlePath, globalDir); err == nil {
						bundled = true
						if *verbose {
							fmt.Printf("[%s] [TRACE] bundle: extracted %s\n", ts(), bundlePath)
						}
					} else if *verbose {
						fmt.Printf("[%s] [TRACE] bundle: targz extract error: %v\n", ts(), err)
					}
				}
			}
		}

		if bundled {
			// Copy from global into targets
			srcOlaf := filepath.Join(globalDir, ".olaf")
			srcGithub := filepath.Join(globalDir, ".github")
			srcWindsurf := filepath.Join(globalDir, ".windsurf")
			
			if multiMode {
				for _, rp := range targets {
					// Copy .olaf directory
					dst := filepath.Join(rp, ".olaf")
					_ = os.MkdirAll(filepath.Dir(dst), 0o755)
					if err := syncx.CopyDir(srcOlaf, dst); err != nil {
						fmt.Fprintf(os.Stderr, "Copy .olaf failed for %s: %v\n", rp, err)
					}
					
					// Copy .github directory if it exists in bundle
					if _, err := os.Stat(srcGithub); err == nil {
						dstGithub := filepath.Join(rp, ".github")
						if err := syncx.CopyDir(srcGithub, dstGithub); err != nil && *verbose {
							fmt.Printf("[%s] [TRACE] bundle: copy .github failed for %s: %v\n", ts(), rp, err)
						}
					}
					
					// Copy .windsurf directory if it exists in bundle
					if _, err := os.Stat(srcWindsurf); err == nil {
						dstWindsurf := filepath.Join(rp, ".windsurf")
						if err := syncx.CopyDir(srcWindsurf, dstWindsurf); err != nil && *verbose {
							fmt.Printf("[%s] [TRACE] bundle: copy .windsurf failed for %s: %v\n", ts(), rp, err)
						}
					}
					
					// Ensure .git/info/exclude for each repository
					if err := syncx.EnsureGitExcludeInDir(rp); err != nil && *verbose {
						fmt.Printf("[%s] [TRACE] bundle: ensure git exclude failed for %s: %v\n", ts(), rp, err)
					}
				}
				fmt.Println("\nDone (bundle install).")
				return
			} else {
				// Single mode - copy all directories
				dst := filepath.Join(".olaf")
				if err := syncx.CopyDir(srcOlaf, dst); err == nil {
					// Also copy .github and .windsurf if they exist
					if _, err := os.Stat(srcGithub); err == nil {
						if err := syncx.CopyDir(srcGithub, ".github"); err != nil && *verbose {
							fmt.Printf("[%s] [TRACE] bundle: copy .github failed: %v\n", ts(), err)
						}
					}
					if _, err := os.Stat(srcWindsurf); err == nil {
						if err := syncx.CopyDir(srcWindsurf, ".windsurf"); err != nil && *verbose {
							fmt.Printf("[%s] [TRACE] bundle: copy .windsurf failed: %v\n", ts(), err)
						}
					}
					// Ensure .git/info/exclude for current repository
					if err := syncx.EnsureGitExclude(); err != nil && *verbose {
						fmt.Printf("[%s] [TRACE] bundle: ensure git exclude failed: %v\n", ts(), err)
					}
					fmt.Println("\nDone (bundle install).")
					return
				} else if *verbose {
					fmt.Printf("[%s] [TRACE] bundle: copy to working dir failed: %v\n", ts(), err)
				}
			}
		}
	}

	// 2) Populate reference into tmp (remote-first, local fallback)
	fmt.Println("\nDownloading reference from primary repo → .olaf/.tmp-reference …")
	if err := syncx.DownloadDir(syncx.Repo{Owner: primary.Owner, Name: primary.Repo, Branch: primary.Branch}, "core/reference", tmpRef, ghTokenGlobal); err != nil {
		if useLocal && localRefExists {
			fmt.Println("Remote reference fetch failed; using local reference → .olaf/.tmp-reference …")
			util.MustNoErr(syncx.CopyDir(localRefPath, tmpRef))
			usedLocalRef = true
		} else {
			util.MustNoErr(err)
		}
	}

	// 2b) Adapt collections to only the user-selected ones and remove registry from tmpRef
	{
		// Build filtered collections payload
		type coll struct {
			ID           string   `json:"id"`
			Name         string   `json:"name"`
			Description  string   `json:"description"`
			Competencies []string `json:"competencies"`
		}
		payload := struct {
			Collections []coll `json:"collections"`
		}{Collections: []coll{}}
		for _, id := range selected {
			c := ordered[id]
			payload.Collections = append(payload.Collections, coll{ID: c.ID, Name: c.Name, Description: c.Description, Competencies: c.Competencies})
		}
		b, merr := json.MarshalIndent(payload, "", "  ")
		util.MustNoErr(merr)
		util.MustNoErr(syncx.WriteFileAtomic(filepath.Join(tmpRef, "competency-collections.json"), b))
		_ = os.Remove(filepath.Join(tmpRef, "olaf-registry.json"))
		if *verbose {
			ap1, _ := filepath.Abs(filepath.Join(tmpRef, "competency-collections.json"))
			fmt.Printf("[%s] [TRACE] collections: filtered -> %s (count=%d)\n", ts(), ap1, len(payload.Collections))
			ap2, _ := filepath.Abs(filepath.Join(tmpRef, "olaf-registry.json"))
			fmt.Printf("[%s] [TRACE] registry: removed from TMP if present -> %s\n", ts(), ap2)
		}
	}

	// 3) Build competency-to-repo mapping based on selected collections
	compToRepo := map[string]model.RepoRef{}
	for _, id := range selected {
		if id == "global" {
			// Aggregate from all non-global collections preserving first-seen precedence
			for cid, coll := range ordered {
				if cid == "global" {
					continue
				}
				srcRepo := byRepo[cid]
				for _, comp := range coll.Competencies {
					if _, exists := compToRepo[comp]; !exists {
						compToRepo[comp] = srcRepo
					}
				}
			}
			continue
		}
		coll := ordered[id]
		srcRepo := byRepo[id]
		for _, comp := range coll.Competencies {
			if _, exists := compToRepo[comp]; !exists {
				compToRepo[comp] = srcRepo
			}
		}
	}

	// Download competencies in repo order (respecting precedence) - PARALLEL VERSION
	downloaded := map[string]bool{}

	// Build download/copy queue maintaining repo precedence
	type downloadTask struct {
		comp    string
		srcRepo model.RepoRef
		dst     string
		srcPath string
	}
	var tasks []downloadTask

	// Build tasks preserving repo precedence
	for _, repo := range repos {
		for comp, srcRepo := range compToRepo {
			if downloaded[comp] {
				continue
			}
			if srcRepo.Owner != repo.Owner || srcRepo.Repo != repo.Repo || srcRepo.Branch != repo.Branch {
				continue
			}
			downloaded[comp] = true
			dst := filepath.Join(tmpComps, comp)
			srcPath := path.Join("core/competencies", comp)
			tasks = append(tasks, downloadTask{comp, srcRepo, dst, srcPath})
		}
	}

	// Parallel download with worker pool
	maxWorkers := *workersFlag
	if maxWorkers < 1 {
		maxWorkers = 1
	}
	taskChan := make(chan downloadTask, len(tasks))
	errChan := make(chan error, len(tasks))
	doneChan := make(chan bool)

	actionWord := "Downloading"
	fmt.Printf("\n%s %d competencies with %d parallel workers...\n", actionWord, len(tasks), maxWorkers)
	startTime := time.Now()

	// Track active workers for debugging
	var activeWorkers sync.Map

	// Start workers
	for i := 0; i < maxWorkers; i++ {
		go func(workerID int) {
			for task := range taskChan {
				activeWorkers.Store(workerID, task.comp)
				taskStart := time.Now()
				if *verbose {
					// Show currently active workers
					active := []string{}
					activeWorkers.Range(func(k, v interface{}) bool {
						active = append(active, fmt.Sprintf("W%d:%s", k.(int), v.(string)))
						return true
					})
					fmt.Printf("[%s] [TRACE] Active workers: %s\n", ts(), strings.Join(active, ", "))
				}
				fmt.Printf("- [Worker %d] Download competency %s (manifest + skills) from %s/%s@%s → %s\n",
					workerID, task.comp, task.srcRepo.Owner, task.srcRepo.Repo, task.srcRepo.Branch, task.dst)
				err := syncx.DownloadCompetencyWithSkills(
					syncx.Repo{Owner: task.srcRepo.Owner, Name: task.srcRepo.Repo, Branch: task.srcRepo.Branch},
					task.comp, filepath.Dir(task.dst), ghTokenGlobal)
				activeWorkers.Delete(workerID)
				if err != nil {
					// Remote failed; attempt local fallback if allowed and present
					if useLocal {
						manifestPath := filepath.Join("core", "competencies", task.comp, "competency-manifest.json")
						if _, statErr := os.Stat(manifestPath); statErr == nil {
							fmt.Printf("- [Worker %d] Fallback copy competency %s (manifest + skills) from local → %s\n", workerID, task.comp, task.dst)
							if cerr := syncx.CopyCompetencyWithSkills(task.comp, filepath.Dir(task.dst)); cerr == nil {
								usedLocalComp = true
								if *verbose {
									fmt.Printf("[%s] [TRACE] Worker %d fallback copied %s in %v\n", ts(), workerID, task.comp, time.Since(taskStart))
								}
								continue
							} else {
								errChan <- fmt.Errorf("failed to copy %s: %w", task.comp, cerr)
								continue
							}
						}
					}
					errChan <- fmt.Errorf("failed to download %s: %w", task.comp, err)
				} else if *verbose {
					fmt.Printf("[%s] [TRACE] Worker %d completed %s in %v\n", ts(), workerID, task.comp, time.Since(taskStart))
				}
			}
			doneChan <- true
		}(i)
	}

	// Send tasks
	for _, task := range tasks {
		taskChan <- task
	}
	close(taskChan)

	// Wait for completion
	for i := 0; i < maxWorkers; i++ {
		<-doneChan
	}
	close(errChan)

	elapsed := time.Since(startTime)
	avgStr := "n/a"
	if len(tasks) > 0 {
		avgStr = (elapsed / time.Duration(len(tasks))).String()
	}
	fmt.Printf("\nCompleted %s %d competencies in %v (avg: %s per competency)\n",
		strings.ToLower(actionWord), len(tasks), elapsed, avgStr)

	// Check for errors
	var downloadErrors []error
	for err := range errChan {
		downloadErrors = append(downloadErrors, err)
	}
	if len(downloadErrors) > 0 {
		for _, err := range downloadErrors {
			fmt.Fprintf(os.Stderr, "ERROR: %v\n", err)
		}
		util.MustNoErr(fmt.Errorf("encountered %d download errors", len(downloadErrors)))
	}

	// 4) Generate query-competency index from downloaded manifests in TMP (atomic)
	fmt.Println("\nGenerating query-competency-index.md …")
	compIDs := make([]string, 0, len(downloaded))
	for id := range downloaded {
		compIDs = append(compIDs, id)
	}
	sort.Strings(compIDs)
	idxContent, err := syncx.GenerateIndexFrom(compIDs, "custom", tmpComps)
	util.MustNoErr(err)
	util.MustNoErr(os.WriteFile(filepath.Join(tmpRef, "query-competency-index.md"), []byte(idxContent), 0o644))
	if *verbose {
		ap, _ := filepath.Abs(filepath.Join(tmpRef, "query-competency-index.md"))
		fmt.Printf("[%s] [TRACE] index: written to TMP %s\n", ts(), ap)
	}

	// 5) Atomically swap tmp dirs into place
	if !multiMode {
		util.MustNoErr(syncx.ReplaceDirAtomic(tmpRef, filepath.Join(".olaf", "core", "reference")))
		util.MustNoErr(syncx.ReplaceDirAtomic(tmpComps, filepath.Join(".olaf", "core", "competencies")))
		fmt.Println("✓ index written at .olaf/core/reference/query-competency-index.md")
	}

	if !multiMode {
		// 6) Refresh /olaf-* commands in .github/prompts and .windsurf/workflows (atomic)
		fmt.Println("\nRefreshing /olaf-* command files …")
		util.MustNoErr(syncx.RefreshCommandsAtomic(compIDs))

		// Skip remote-dependent updates only if any local fallback was used
		if !(usedLocalRef || usedLocalComp) {
			// 7) Replace bootstrap-olaf.md/olaf-bootstrap.md in Windsurf rules and Kiro steering from primary (best-effort)
			fmt.Println("\nSyncing bootstrap-olaf.md …")
			util.MustNoErr(syncx.SyncBootstrap(syncx.Repo{Owner: primary.Owner, Name: primary.Repo, Branch: primary.Branch}, ghTokenGlobal, *verbose))

			// 8) Sync whitelisted scripts from olaf-script.json (best-effort, atomic writes)
			fmt.Println("\nSyncing scripts from olaf-script.json …")
			util.MustNoErr(syncx.SyncScripts(syncx.Repo{Owner: primary.Owner, Name: primary.Repo, Branch: primary.Branch}, ghTokenGlobal))
		} else if *verbose {
			fmt.Printf("[%s] [TRACE] local-fallback used: skipped remote-dependent updates (bootstrap, scripts)\n", ts())
		}

		// 10) Ensure .git/info/exclude contains required patterns
		fmt.Println("\nEnsuring .git/info/exclude …")
		util.MustNoErr(syncx.EnsureGitExclude())

		// 11) Ensure OLAF data scaffolding and docs structure
		fmt.Println("\nEnsuring OLAF data scaffolding …")
		// Internal working directories under .olaf
		util.MustNoErr(os.MkdirAll(filepath.Join(".olaf", "data", "staging"), 0o755))
		util.MustNoErr(os.MkdirAll(filepath.Join(".olaf", "carry-over"), 0o755))
		util.MustNoErr(os.MkdirAll(filepath.Join(".olaf", "stash"), 0o755))

		// 11a) Save seed repository information
		fmt.Println("\nSaving seed repository information …")
		seedToPersist := model.Seed{
			Organization: primary.Owner,
			Repo:         primary.Repo,
			Branch:       primary.Branch,
		}
		if strings.TrimSpace(seedToPersist.Branch) == "" {
			seedToPersist.Branch = "main"
		}
		util.MustNoErr(configx.SaveSeed(filepath.Join(".", configx.OlafConfigFilename), seedToPersist))
		if *verbose {
			fmt.Printf("[%s] [TRACE] seed info written to %s\n", ts(), configx.OlafConfigFilename)
		}
		if home, herr := os.UserHomeDir(); herr == nil {
			globalSeedPath := filepath.Join(home, ".olaf-global", configx.OlafConfigFilename)
			if _, statErr := os.Stat(globalSeedPath); errors.Is(statErr, os.ErrNotExist) {
				if err := configx.SaveSeed(globalSeedPath, seedToPersist); err != nil {
					if *verbose {
						fmt.Printf("[%s] [TRACE] seed: unable to create global copy (%v)\n", ts(), err)
					}
				} else if *verbose {
					fmt.Printf("[%s] [TRACE] seed: global copy created at %s\n", ts(), globalSeedPath)
				}
			} else if statErr != nil {
				if *verbose {
					fmt.Printf("[%s] [TRACE] seed: unable to inspect global seed (%v)\n", ts(), statErr)
				}
			} else if *verbose {
				fmt.Printf("[%s] [TRACE] seed: global copy preserved at %s\n", ts(), globalSeedPath)
			}
		}

		// ... (rest of the code remains the same)

		// Multi-repo: write to global cache and replicate
		home, _ := os.UserHomeDir()
		globalRoot := filepath.Join(home, ".olaf-global")
		fmt.Printf("\nUpdating global cache at %s …\n", globalRoot)
		util.MustNoErr(syncx.ReplaceDirAtomic(tmpRef, filepath.Join(globalRoot, "core", "reference")))
		util.MustNoErr(syncx.ReplaceDirAtomic(tmpComps, filepath.Join(globalRoot, "core", "competencies")))

		// ... (rest of the code remains the same)

		seedCopy := model.Seed{
			Organization: primary.Owner,
			Repo:         primary.Repo,
			Branch:       primary.Branch,
		}
		if strings.TrimSpace(seedCopy.Branch) == "" {
			seedCopy.Branch = "main"
		}
		_ = configx.SaveSeed(filepath.Join(".", configx.OlafConfigFilename), seedCopy)
		// Note: Multi-repo post-processing skipped for stability in this build.
		// It previously included worker-pool updates and reporting.
	}
}

func fetchRegistry(primary model.RepoRef, token string, allowLocal bool, verbose bool, allowRaw bool) (*model.Registry, error) {
	// Try local fallback first if allowed
	if allowLocal {
		if p, ok := util.FindFileUpwards(configx.RegistryRelPath, 6); ok {
			if verbose {
				fmt.Printf("[%s] [TRACE] registry: LOCAL %s\n", ts(), p)
			}
			if reg, err := configx.LocalFallback(p); err == nil {
				if verbose {
					fmt.Printf("[%s] [TRACE] registry: LOCAL OK %s\n", ts(), p)
				}
				return &model.Registry{SecondaryRepos: reg.SecondaryRepos, UseOSS: reg.UseOSS}, nil
			} else if verbose {
				fmt.Printf("[%s] [TRACE] registry: LOCAL miss %s (%v)\n", ts(), p, err)
			}
		}
	}
	// Attempt API load from primary if token provided
	if strings.TrimSpace(token) != "" && strings.TrimSpace(primary.Branch) != "" {
		if verbose {
			fmt.Printf("[%s] [TRACE] registry: API %s/%s@%s path=%s\n", ts(), primary.Owner, primary.Repo, primary.Branch, configx.RegistryRelPath)
		}
		if reg, err := configx.LoadRegistry(primary.Owner, primary.Repo, primary.Branch, token); err == nil {
			return &model.Registry{SecondaryRepos: reg.SecondaryRepos, UseOSS: reg.UseOSS}, nil
		} else if verbose {
			fmt.Printf("[%s] [TRACE] registry: API miss %s/%s@%s (%v)\n", ts(), primary.Owner, primary.Repo, primary.Branch, err)
		}
	}
	// As a safe fallback, return an empty registry
	return &model.Registry{SecondaryRepos: []string{}, UseOSS: false}, nil
}

// apiGetDefaultBranch returns the default branch name for a repo using GitHub API
func apiGetDefaultBranch(r model.RepoRef, token string) (string, error) {
	if strings.TrimSpace(token) == "" {
		return "", errors.New("no token")
	}
	u := fmt.Sprintf("https://api.github.com/repos/%s/%s", r.Owner, r.Repo)
	req, _ := http.NewRequest("GET", u, nil)
	req.Header.Set("Accept", "application/vnd.github.v3+json")
	req.Header.Set("User-Agent", "olaf-cli")
	req.Header.Set("Authorization", "token "+token)
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()
	if resp.StatusCode < 200 || resp.StatusCode >= 300 {
		return "", fmt.Errorf("GET %s -> %d", u, resp.StatusCode)
	}
	var dv struct {
		DefaultBranch string `json:"default_branch"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&dv); err != nil {
		return "", err
	}
	return strings.TrimSpace(dv.DefaultBranch), nil
}

// printRootHelp shows top-level usage and available subcommands
func printRootHelp() {
	fmt.Fprintf(os.Stderr, "Olaf CLI\n")
	fmt.Fprintf(os.Stderr, "Usage:\n")
	fmt.Fprintf(os.Stderr, "  olaf [--version] [--help]\n")
	fmt.Fprintf(os.Stderr, "  olaf install [flags]\n")
	fmt.Fprintf(os.Stderr, "  olaf ls [flags]\n")
	fmt.Fprintf(os.Stderr, "  olaf bundle [flags]\n")
	fmt.Fprintf(os.Stderr, "  olaf distribute [flags]\n")
	fmt.Fprintf(os.Stderr, "  olaf seed [--local] [--global] [--repo <url>] [--branch <name>] [--non-interactive]\n\n")
	fmt.Fprintf(os.Stderr, "Common:\n")
	fmt.Fprintf(os.Stderr, "  -v, --version   Print version and exit\n")
	fmt.Fprintf(os.Stderr, "  -h, --help      Show this help\n\n")
	fmt.Fprintf(os.Stderr, "Run 'olaf <command> --help' for command-specific flags.\n")
}

// handleLs lists available skills that the user can invoke
func handleLs(args []string) {
	fs := flag.NewFlagSet("ls", flag.ExitOnError)
	verbose := fs.Bool("verbose", false, "Show detailed skill information")
	help := fs.Bool("help", false, "Show help for ls")
	fs.Usage = func() {
		fmt.Fprintf(os.Stderr, "Usage: olaf ls [flags]\n")
		fmt.Fprintf(os.Stderr, "  Lists all available skills in the current repository\n\n")
		fs.PrintDefaults()
	}
	_ = fs.Parse(args)
	if *help {
		fs.Usage()
		return
	}

	// Find repository root
	repoRoot := "."
	if p, ok := util.FindFileUpwards(".git", 12); ok {
		repoRoot = filepath.Dir(p)
	}

	// Look for skills in .olaf/core/skills
	skillsDir := filepath.Join(repoRoot, ".olaf", "core", "skills")
	
	if _, err := os.Stat(skillsDir); os.IsNotExist(err) {
		fmt.Println("No OLAF installation found in this repository.")
		fmt.Println("Run 'olaf install' first.")
		return
	}

	// Read all skill directories
	entries, err := os.ReadDir(skillsDir)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error reading skills directory: %v\n", err)
		return
	}

	var skills []struct {
		ID          string
		Name        string
		Description string
		Commands    []string
	}

	for _, entry := range entries {
		if !entry.IsDir() {
			continue
		}

		skillID := entry.Name()
		manifestPath := filepath.Join(skillsDir, skillID, "skill-manifest.json")
		
		data, err := os.ReadFile(manifestPath)
		if err != nil {
			if *verbose {
				fmt.Fprintf(os.Stderr, "[WARN] Could not read manifest for %s: %v\n", skillID, err)
			}
			continue
		}

		var manifest struct {
			Name        string `json:"name"`
			Description string `json:"description"`
			Commands    []struct {
				Name string `json:"name"`
			} `json:"commands"`
		}

		if err := json.Unmarshal(data, &manifest); err != nil {
			if *verbose {
				fmt.Fprintf(os.Stderr, "[WARN] Could not parse manifest for %s: %v\n", skillID, err)
			}
			continue
		}

		cmdNames := make([]string, len(manifest.Commands))
		for i, cmd := range manifest.Commands {
			cmdNames[i] = cmd.Name
		}

		skills = append(skills, struct {
			ID          string
			Name        string
			Description string
			Commands    []string
		}{
			ID:          skillID,
			Name:        manifest.Name,
			Description: manifest.Description,
			Commands:    cmdNames,
		})
	}

	if len(skills) == 0 {
		fmt.Println("No skills found.")
		return
	}

	// Sort by ID
	sort.Slice(skills, func(i, j int) bool {
		return skills[i].ID < skills[j].ID
	})

	fmt.Printf("Available skills (%d found):\n\n", len(skills))
	for _, skill := range skills {
		// Use name if available, otherwise use ID
		displayName := skill.Name
		if displayName == "" {
			displayName = skill.ID
		}
		
		fmt.Printf("  • %s", displayName)
		// Only show ID in parentheses if it's different from the name and name is not empty
		if skill.Name != "" && skill.Name != skill.ID {
			fmt.Printf(" (%s)", skill.ID)
		}
		fmt.Println()
		
		if *verbose && skill.Description != "" {
			fmt.Printf("    %s\n", skill.Description)
		}
		
		if len(skill.Commands) > 0 {
			fmt.Printf("    Commands: %s\n", strings.Join(skill.Commands, ", "))
		}
		
		if *verbose {
			fmt.Println()
		}
	}
	
	if !*verbose {
		fmt.Println("\nUse --verbose for detailed information")
	}
}

// handleBundle generates archives from local repo content
func handleBundle(args []string) {
	fs := flag.NewFlagSet("bundle", flag.ExitOnError)
	outDir := fs.String("out", "", "Output directory for bundles (defaults to <repo-root>/.olaf/bundles)")
	verbose := fs.Bool("verbose", false, "Verbose output for bundle process")
	help := fs.Bool("help", false, "Show help for bundle")
	fs.Usage = func() {
		fmt.Fprintf(os.Stderr, "Usage: olaf bundle [--out <dir>]\n")
		fs.PrintDefaults()
	}
	_ = fs.Parse(args)
	if *help {
		fs.Usage()
		return
	}

	// Resolve repository root
	repoRoot := "."
	if p, ok := util.FindFileUpwards(".git", 12); ok {
		repoRoot = filepath.Dir(p)
		_ = os.Chdir(repoRoot)
	}
	if *verbose {
		fmt.Printf("[%s] [TRACE] bundle: repoRoot=%s\n", ts(), repoRoot)
	}

	// Define base paths inside repository (anchored to repo root)
	compsBase := filepath.Join(repoRoot, ".olaf", "core", "competencies")
	refBase := filepath.Join(repoRoot, ".olaf", "core", "reference")
	collPath := filepath.Join(refBase, "competency-collections.json")

	// Load collections file
	var cf collx.CollectionsFile
	if b, err := os.ReadFile(collPath); err == nil {
		_ = json.Unmarshal(b, &cf)
	}

	// Extract competencies from public collections only
	publicCompetencies := make(map[string]struct{})
	for _, coll := range cf.Collections {
		// Default to public if exposure not specified for backwards compatibility
		exposure := coll.Exposure
		if exposure == "" {
			exposure = "public"
		}
		// Only include competencies from public collections
		if exposure == "public" {
			for _, compID := range coll.Competencies {
				publicCompetencies[compID] = struct{}{}
			}
		}
	}
	if *verbose {
		compIDs := make([]string, 0, len(publicCompetencies))
		for id := range publicCompetencies {
			compIDs = append(compIDs, id)
		}
		fmt.Printf("[%s] [TRACE] bundle: public competencies=%v\n", ts(), compIDs)
	}

	// Collect skills referenced by public competencies
	publicSkills := make(map[string]struct{})
	for compID := range publicCompetencies {
		manifestPath := filepath.Join(compsBase, compID, "competency-manifest.json")
		if b, err := os.ReadFile(manifestPath); err == nil {
			var manifest struct {
				BOM struct {
					EntryPoints []struct {
						ID       string `json:"id"`
						Manifest string `json:"manifest"`
					} `json:"entry_points"`
				} `json:"bom"`
			}
			if json.Unmarshal(b, &manifest) == nil {
				for _, ep := range manifest.BOM.EntryPoints {
					// Extract skill ID from manifest path like "skills/review-code/skill-manifest.json"
					if strings.HasPrefix(ep.Manifest, "skills/") {
						parts := strings.Split(ep.Manifest, "/")
						if len(parts) >= 2 {
							skillID := parts[1]
							publicSkills[skillID] = struct{}{}
						}
					}
				}
			}
		}
	}
	if *verbose {
		skillIDs := make([]string, 0, len(publicSkills))
		for id := range publicSkills {
			skillIDs = append(skillIDs, id)
		}
		fmt.Printf("[%s] [TRACE] bundle: public skills=%v\n", ts(), skillIDs)
	}

	// compute set of existing competency IDs from filesystem
	existing := map[string]struct{}{}
	if entries, err := os.ReadDir(compsBase); err == nil {
		for _, e := range entries {
			if e.IsDir() {
				// Only include if it's in a public collection
				if _, isPublic := publicCompetencies[e.Name()]; isPublic {
					existing[e.Name()] = struct{}{}
				}
			}
		}
	}

	// stage bundle content
	staging, err := os.MkdirTemp("", "olaf-bundle-")
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	defer os.RemoveAll(staging)

	// Build bundle content from manifest, with safe defaults
	type bundleManifest struct {
		Include  []string `json:"include"`
		Skeleton []string `json:"skeleton"`
		Exclude  []string `json:"exclude"`
	}
	var bm bundleManifest
	// Defaults when manifest is absent
	defaultIncludes := []string{
		".github/prompts",
		".github/instructions",
		".windsurf/rules",
		".windsurf/workflows",
		".olaf/core/reference",
		".olaf/core/competencies",
		".olaf/scripts",
		".olaf/carry-over",
		".olaf/stash",
		".olaf/work/staging",
		".olaf/work/sessions",
		".olaf/docs",
	}
	defaultSkeletons := []string{
		".olaf/data/staging",
	}
	// Locate manifest: prefer scripts/olaf version, fallback to repo .olaf
	usedManPath := ""
	manPathScripts := filepath.Join(repoRoot, ".olaf", "core", "scripts", "olaf", "bundle.manifest.json")
	manPathRoot := filepath.Join(repoRoot, ".olaf", "bundle.manifest.json")
	if b, err := os.ReadFile(manPathScripts); err == nil {
		_ = json.Unmarshal(b, &bm)
		usedManPath = manPathScripts
	} else if b, err := os.ReadFile(manPathRoot); err == nil {
		_ = json.Unmarshal(b, &bm)
		usedManPath = manPathRoot
	}
	if len(bm.Include) == 0 {
		bm.Include = defaultIncludes
	}
	if len(bm.Skeleton) == 0 {
		bm.Skeleton = defaultSkeletons
	}
	if *verbose {
		fmt.Printf("[%s] [TRACE] bundle: manifest=%s\n", ts(), usedManPath)
		if bb, err := json.Marshal(bm.Include); err == nil {
			fmt.Printf("[%s] [TRACE] bundle: include=%s\n", ts(), string(bb))
		}
		if bb, err := json.Marshal(bm.Skeleton); err == nil {
			fmt.Printf("[%s] [TRACE] bundle: skeleton=%s\n", ts(), string(bb))
		}
		if bb, err := json.Marshal(bm.Exclude); err == nil {
			fmt.Printf("[%s] [TRACE] bundle: exclude=%s\n", ts(), string(bb))
		}
	}

	// Normalize excludes as prefixes (repo-root-relative, with forward slashes)
	normEx := make([]string, 0, len(bm.Exclude))
	for _, e := range bm.Exclude {
		ee := filepath.ToSlash(strings.TrimSpace(e))
		ee = strings.TrimPrefix(ee, "./")
		if ee == "" {
			continue
		}
		if strings.HasSuffix(ee, "/") { // keep dir marker
			normEx = append(normEx, ee)
		} else {
			normEx = append(normEx, ee)
		}
	}
	matchesExclude := func(repoRel string) bool {
		rr := filepath.ToSlash(strings.TrimPrefix(repoRel, "./"))
		for _, p := range normEx {
			if strings.HasSuffix(p, "/") {
				if strings.HasPrefix(rr+"/", p) {
					return true
				}
			} else {
				if rr == p || strings.HasPrefix(rr, p+"/") {
					return true
				}
			}
		}
		return false
	}

	// Helper to check if a competency should be included (only public)
	shouldIncludeCompetency := func(compID string) bool {
		_, isPublic := publicCompetencies[compID]
		return isPublic
	}

	// Helper to check if a skill should be included (only referenced by public competencies)
	shouldIncludeSkill := func(skillID string) bool {
		_, isPublic := publicSkills[skillID]
		return isPublic
	}

	// Copy includes relative to repo root into staging
	var copiedFiles, copiedDirs, skippedMissing, skippedPrivate int
	for _, rel := range bm.Include {
		rel = filepath.ToSlash(strings.TrimSpace(rel))
		if rel == "" {
			continue
		}
		src := filepath.Join(repoRoot, rel)
		dst := filepath.Join(staging, rel)
		repoRel := rel
		if matchesExclude(repoRel) {
			continue
		}
		
		// Special handling for competencies and skills directories
		isOlafCore := repoRel == ".olaf/core" || strings.HasSuffix(repoRel, "/.olaf/core")
		isCompetenciesDir := strings.HasSuffix(repoRel, ".olaf/core/competencies") || repoRel == ".olaf/core/competencies"
		isSkillsDir := strings.HasSuffix(repoRel, ".olaf/core/skills") || repoRel == ".olaf/core/skills"
		
		if fi, err := os.Stat(src); err == nil {
			if fi.IsDir() {
				// selective copy with excludes applied relative to this include root
				_ = copyDirSelective(src, dst, func(inner string, isDir bool) bool {
					repoRelInner := filepath.ToSlash(path.Join(repoRel, inner))
					if matchesExclude(repoRelInner) {
						return true
					}
					
					// Filter private competencies when copying .olaf/core or .olaf/core/competencies
					if isOlafCore || isCompetenciesDir {
						innerClean := strings.TrimPrefix(inner, "/")
						
						// Check if path is under competencies/
						var compID string
						if isOlafCore {
							// Path format: competencies/COMP_ID/...
							if strings.HasPrefix(innerClean, "competencies/") {
								parts := strings.Split(strings.TrimPrefix(innerClean, "competencies/"), "/")
								if len(parts) > 0 && parts[0] != "" {
									compID = parts[0]
								}
							}
						} else if isCompetenciesDir {
							// Path format: COMP_ID/...
							parts := strings.Split(innerClean, "/")
							if len(parts) > 0 && parts[0] != "" {
								compID = parts[0]
							}
						}
						
						// If we identified a competency ID, check if it should be filtered
						if compID != "" && !shouldIncludeCompetency(compID) {
							// Construct the relative path to check
							var checkPath string
							if isOlafCore {
								checkPath = "competencies/" + compID
							} else {
								checkPath = compID
							}
							
							// Skip the entire competency directory and all its contents
							if innerClean == checkPath || strings.HasPrefix(innerClean, checkPath+"/") {
								if *verbose && innerClean == checkPath {
									fmt.Printf("[%s] [TRACE] bundle: skipping private/internal competency %s\n", ts(), compID)
								}
								if innerClean == checkPath {
									skippedPrivate++
								}
								if isDir {
									return true // return SkipDir for directories
								}
								return true // skip files too
							}
						}
					}
					
					// Filter private skills when copying .olaf/core or .olaf/core/skills
					if isOlafCore || isSkillsDir {
						innerClean := strings.TrimPrefix(inner, "/")
						
						// Check if path is under skills/
						var skillID string
						if isOlafCore {
							// Path format: skills/SKILL_ID/...
							if strings.HasPrefix(innerClean, "skills/") {
								parts := strings.Split(strings.TrimPrefix(innerClean, "skills/"), "/")
								if len(parts) > 0 && parts[0] != "" {
									skillID = parts[0]
								}
							}
						} else if isSkillsDir {
							// Path format: SKILL_ID/...
							parts := strings.Split(innerClean, "/")
							if len(parts) > 0 && parts[0] != "" {
								skillID = parts[0]
							}
						}
						
						// If we identified a skill ID, check if it should be filtered
						if skillID != "" && !shouldIncludeSkill(skillID) {
							// Construct the relative path to check
							var checkPath string
							if isOlafCore {
								checkPath = "skills/" + skillID
							} else {
								checkPath = skillID
							}
							
							// Skip the entire skill directory and all its contents
							if innerClean == checkPath || strings.HasPrefix(innerClean, checkPath+"/") {
								if *verbose && innerClean == checkPath {
									fmt.Printf("[%s] [TRACE] bundle: skipping unused skill %s\n", ts(), skillID)
								}
								if isDir {
									return true // return SkipDir for directories
								}
								return true // skip files too
							}
						}
					}
					
					// count copies
					if isDir {
						copiedDirs++
					} else {
						copiedFiles++
					}
					return false
				})
				if *verbose {
					fmt.Printf("[%s] [TRACE] bundle: copied dir %s -> %s\n", ts(), rel, dst)
				}
			} else {
				if err := os.MkdirAll(filepath.Dir(dst), 0o755); err == nil {
					if b, e := os.ReadFile(src); e == nil {
						if !matchesExclude(repoRel) {
							_ = os.WriteFile(dst, b, 0o644)
							copiedFiles++
							if *verbose {
								fmt.Printf("[%s] [TRACE] bundle: copied file %s -> %s\n", ts(), rel, dst)
							}
						}
					}
				}
			}
		} else if *verbose {
			skippedMissing++
			fmt.Printf("[%s] [TRACE] bundle: missing %s (skip)\n", ts(), rel)
		}
	}

	// Create skeleton directories
	for _, rel := range bm.Skeleton {
		rel = filepath.ToSlash(strings.TrimSpace(rel))
		if rel == "" {
			continue
		}
		_ = os.MkdirAll(filepath.Join(staging, rel), 0o755)
		if *verbose {
			fmt.Printf("[%s] [TRACE] bundle: ensure dir %s\n", ts(), rel)
		}
	}

	// Determine final output directory at repo root unless overridden
	finalOut := *outDir
	if strings.TrimSpace(finalOut) == "" {
		finalOut = filepath.Join(repoRoot, ".olaf", "bundles")
	}
	if err := os.MkdirAll(finalOut, 0o755); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	// Only create latest versions (no timestamp)
	zipLatestPath := filepath.Join(finalOut, "olaf.bundle-latest.zip")
	tgzLatestPath := filepath.Join(finalOut, "olaf.bundle-latest.tar.gz")
	if err := createZipFromDir(staging, zipLatestPath); err != nil {
		fmt.Fprintf(os.Stderr, "zip failed: %v\n", err)
		os.Exit(1)
	}
	if err := createTarGzFromDir(staging, tgzLatestPath); err != nil {
		fmt.Fprintf(os.Stderr, "tar.gz failed: %v\n", err)
		os.Exit(1)
	}
	if *verbose {
		fmt.Printf("[%s] [TRACE] bundle: copied files=%d dirs=%d missing=%d private=%d\n", ts(), copiedFiles, copiedDirs, skippedMissing, skippedPrivate)
	}
	if skippedPrivate > 0 {
		fmt.Printf("filtered: %d private competencies excluded from bundle\n", skippedPrivate)
	}
	fmt.Printf("generated: %s\n", zipLatestPath)
	fmt.Printf("generated: %s\n", tgzLatestPath)
	
	// Generate bundle manifest with org/repo/branch naming
	if err := generateBundleManifestWithRepoInfo(zipLatestPath, tgzLatestPath, finalOut, *verbose); err != nil {
		fmt.Printf("manifest generation failed: %v\n", err)
	} else {
		fmt.Printf("manifest generated successfully\n")
	}
}

// BundleManifest represents the bundle manifest file structure
type BundleManifest struct {
	Bundles []BundleInfo `json:"bundles"`
}

type BundleInfo struct {
	Name      string `json:"name"`
	SHA256    string `json:"sha256"`
	Timestamp string `json:"timestamp"`
}

// generateBundleManifest creates a manifest file listing the bundles with their SHA256 and timestamp
func generateBundleManifest(zipPath, tgzPath, bundlesDir string) error {
	timestamp := time.Now().UTC().Format(time.RFC3339)
	
	// Calculate SHA256 for both files
	zipSHA, err := calculateSHA256(zipPath)
	if err != nil {
		return fmt.Errorf("failed to calculate SHA256 for zip: %v", err)
	}
	
	tgzSHA, err := calculateSHA256(tgzPath)
	if err != nil {
		return fmt.Errorf("failed to calculate SHA256 for tar.gz: %v", err)
	}
	
	manifest := BundleManifest{
		Bundles: []BundleInfo{
			{
				Name:      filepath.Base(zipPath),
				SHA256:    zipSHA,
				Timestamp: timestamp,
			},
			{
				Name:      filepath.Base(tgzPath),
				SHA256:    tgzSHA,
				Timestamp: timestamp,
			},
		},
	}
	
	manifestPath := filepath.Join(bundlesDir, "bundle-manifest.json")
	manifestData, err := json.MarshalIndent(manifest, "", "  ")
	if err != nil {
		return fmt.Errorf("failed to marshal manifest: %v", err)
	}
	
	if err := os.WriteFile(manifestPath, manifestData, 0644); err != nil {
		return fmt.Errorf("failed to write manifest: %v", err)
	}
	
	return nil
}

// generateBundleManifestWithRepoInfo creates a manifest with standard distribution name
func generateBundleManifestWithRepoInfo(zipPath, tgzPath, bundlesDir string, verbose bool) error {
	// Always use standard manifest name for distribution
	manifestName := "distribution-manifest.json"
	
	timestamp := time.Now().UTC().Format(time.RFC3339)
	
	// Calculate SHA256 for both files
	zipSHA, err := calculateSHA256(zipPath)
	if err != nil {
		return fmt.Errorf("failed to calculate SHA256 for zip: %v", err)
	}
	
	tgzSHA, err := calculateSHA256(tgzPath)
	if err != nil {
		return fmt.Errorf("failed to calculate SHA256 for tar.gz: %v", err)
	}
	
	manifest := BundleManifest{
		Bundles: []BundleInfo{
			{
				Name:      filepath.Base(zipPath),
				SHA256:    zipSHA,
				Timestamp: timestamp,
			},
			{
				Name:      filepath.Base(tgzPath),
				SHA256:    tgzSHA,
				Timestamp: timestamp,
			},
		},
	}
	
	manifestPath := filepath.Join(bundlesDir, manifestName)
	manifestData, err := json.MarshalIndent(manifest, "", "  ")
	if err != nil {
		return fmt.Errorf("failed to marshal manifest: %v", err)
	}
	
	if err := os.WriteFile(manifestPath, manifestData, 0644); err != nil {
		return fmt.Errorf("failed to write manifest: %v", err)
	}
	
	if verbose {
		fmt.Printf("[%s] [TRACE] bundle: generated %s\n", ts(), manifestName)
	}
	
	return nil
}

// handleBundleV2 creates 4 filtered bundles based on competency exposure and skill status
func handleBundleV2(args []string) {
	fs := flag.NewFlagSet("bundle-v2", flag.ExitOnError)
	outDir := fs.String("out", "", "Output directory for bundles (defaults to <repo-root>/.olaf/bundles)")
	verbose := fs.Bool("verbose", false, "Verbose output for bundle process")
	help := fs.Bool("help", false, "Show help for bundle-v2")
	fs.Usage = func() {
		fmt.Fprintf(os.Stderr, "Usage: olaf bundle-v2 [--out <dir>]\n")
		fmt.Fprintf(os.Stderr, "Creates 4 bundle types with competency/skill filtering:\n")
		fmt.Fprintf(os.Stderr, "  - olaf-oss-stable: export+kernel competencies, proven+mainstream skills\n")
		fmt.Fprintf(os.Stderr, "  - olaf-oss-next: export+kernel competencies, all active skills\n")
		fmt.Fprintf(os.Stderr, "  - olaf-enterprise-stable: all competencies, proven+mainstream skills\n")
		fmt.Fprintf(os.Stderr, "  - olaf-experimental: all competencies and skills\n")
		fs.PrintDefaults()
	}
	_ = fs.Parse(args)
	if *help {
		fs.Usage()
		return
	}

	// Resolve repository root
	repoRoot := "."
	if p, ok := util.FindFileUpwards(".git", 12); ok {
		repoRoot = filepath.Dir(p)
		_ = os.Chdir(repoRoot)
	}
	if *verbose {
		fmt.Printf("[%s] [TRACE] bundle-v2: repoRoot=%s\n", ts(), repoRoot)
	}

	// Define bundle types with their filter criteria
	type BundleType struct {
		Name               string
		ExposureFilter     []string
		StatusFilter       []string
	}
	bundleTypes := []BundleType{
		{
			Name:           "oss-stable",
			ExposureFilter: []string{"export", "kernel"},
			StatusFilter:   []string{"proven", "mainstream"},
		},
		{
			Name:           "oss-next",
			ExposureFilter: []string{"export", "kernel"},
			StatusFilter:   []string{"experimental", "proven", "mainstream"},
		},
		{
			Name:           "enterprise-stable",
			ExposureFilter: []string{"export", "internal", "kernel"},
			StatusFilter:   []string{"proven", "mainstream"},
		},
		{
			Name:           "experimental",
			ExposureFilter: []string{"export", "internal", "kernel"},
			StatusFilter:   []string{"experimental", "proven", "mainstream"},
		},
	}

	// Determine output directory
	if *outDir == "" {
		*outDir = filepath.Join(repoRoot, ".olaf", "bundles")
	}
	if err := os.MkdirAll(*outDir, 0755); err != nil {
		fmt.Fprintf(os.Stderr, "Failed to create output directory: %v\n", err)
		os.Exit(1)
	}

	// Create each bundle type
	allBundles := []string{}
	for _, bt := range bundleTypes {
		if *verbose {
			fmt.Printf("[%s] [TRACE] bundle-v2: creating %s bundle\n", ts(), bt.Name)
		}
		
		bundlePaths, err := createFilteredBundle(repoRoot, bt.Name, bt.ExposureFilter, bt.StatusFilter, *outDir, *verbose)
		if err != nil {
			fmt.Fprintf(os.Stderr, "Failed to create %s bundle: %v\n", bt.Name, err)
			continue
		}
		allBundles = append(allBundles, bundlePaths...)
		
		fmt.Printf("generated: %s\n", bundlePaths[0])
		fmt.Printf("generated: %s\n", bundlePaths[1])
	}

	// Generate distribution manifest
	manifestPath := filepath.Join(*outDir, "distribution-manifest.json")
	if err := generateDistributionManifest(allBundles, manifestPath, *verbose); err != nil {
		fmt.Fprintf(os.Stderr, "Failed to generate manifest: %v\n", err)
	} else {
		fmt.Printf("manifest generated successfully: %s\n", manifestPath)
	}
}

// createFilteredBundle creates a single bundle type with exposure and status filtering
func createFilteredBundle(repoRoot, bundleName string, exposureFilter, statusFilter []string, outDir string, verbose bool) ([]string, error) {
	compsBase := filepath.Join(repoRoot, ".olaf", "core", "competencies")
	skillsBase := filepath.Join(repoRoot, ".olaf", "core", "skills")
	refBase := filepath.Join(repoRoot, ".olaf", "core", "reference")
	
	// Create staging directory
	staging, err := os.MkdirTemp("", "olaf-bundle-v2-")
	if err != nil {
		return nil, err
	}
	defer os.RemoveAll(staging)

	// Helper to check if value is in slice
	contains := func(slice []string, val string) bool {
		for _, v := range slice {
			if v == val {
				return true
			}
		}
		return false
	}

	// Filter competencies by exposure
	filteredCompetencies := make(map[string]struct{})
	if entries, err := os.ReadDir(compsBase); err == nil {
		for _, e := range entries {
			if !e.IsDir() {
				continue
			}
			manifestPath := filepath.Join(compsBase, e.Name(), "competency-manifest.json")
			if b, err := os.ReadFile(manifestPath); err == nil {
				var manifest struct {
					Metadata struct {
						Exposure string `json:"exposure"`
					} `json:"metadata"`
				}
				if json.Unmarshal(b, &manifest) == nil {
					exposure := manifest.Metadata.Exposure
					if exposure == "" {
						exposure = "export" // default
					}
					if contains(exposureFilter, exposure) {
						filteredCompetencies[e.Name()] = struct{}{}
					}
				}
			}
		}
	}

	// Filter skills by status
	filteredSkills := make(map[string]struct{})
	if entries, err := os.ReadDir(skillsBase); err == nil {
		for _, e := range entries {
			if !e.IsDir() {
				continue
			}
			manifestPath := filepath.Join(skillsBase, e.Name(), "skill-manifest.json")
			if b, err := os.ReadFile(manifestPath); err == nil {
				var manifest struct {
					Metadata struct {
						Status string `json:"status"`
					} `json:"metadata"`
				}
				if json.Unmarshal(b, &manifest) == nil {
					status := manifest.Metadata.Status
					if status == "" {
						status = "experimental" // default
					}
					if contains(statusFilter, status) {
						filteredSkills[e.Name()] = struct{}{}
					}
				}
			}
		}
	}

	if verbose {
		fmt.Printf("[%s] [TRACE] bundle-v2 %s: filtered %d competencies, %d skills\n", 
			ts(), bundleName, len(filteredCompetencies), len(filteredSkills))
	}

	// Copy filtered content to staging
	stagingOlaf := filepath.Join(staging, ".olaf")
	os.MkdirAll(filepath.Join(stagingOlaf, "core", "competencies"), 0755)
	os.MkdirAll(filepath.Join(stagingOlaf, "core", "skills"), 0755)
	os.MkdirAll(filepath.Join(stagingOlaf, "core", "reference"), 0755)
	os.MkdirAll(filepath.Join(stagingOlaf, "data"), 0755)
	os.MkdirAll(filepath.Join(stagingOlaf, "docs"), 0755)

	// Copy filtered competencies
	for compID := range filteredCompetencies {
		srcPath := filepath.Join(compsBase, compID)
		dstPath := filepath.Join(stagingOlaf, "core", "competencies", compID)
		if err := copyDir(srcPath, dstPath); err != nil {
			if verbose {
				fmt.Printf("[%s] [TRACE] bundle-v2: failed to copy competency %s: %v\n", ts(), compID, err)
			}
		}
	}

	// Copy filtered skills
	for skillID := range filteredSkills {
		srcPath := filepath.Join(skillsBase, skillID)
		dstPath := filepath.Join(stagingOlaf, "core", "skills", skillID)
		if err := copyDir(srcPath, dstPath); err != nil {
			if verbose {
				fmt.Printf("[%s] [TRACE] bundle-v2: failed to copy skill %s: %v\n", ts(), skillID, err)
			}
		}
	}

	// Copy reference files
	copyDir(refBase, filepath.Join(stagingOlaf, "core", "reference"))
	
	// Copy data and docs
	copyDir(filepath.Join(repoRoot, ".olaf", "data"), filepath.Join(stagingOlaf, "data"))
	copyDir(filepath.Join(repoRoot, ".olaf", "docs"), filepath.Join(stagingOlaf, "docs"))

	// Copy root files
	for _, file := range []string{"README.md", "LICENSE", "STARTER-GUIDE.md", "deployment-manifest.yml"} {
		srcPath := filepath.Join(repoRoot, file)
		dstPath := filepath.Join(staging, file)
		if _, err := os.Stat(srcPath); err == nil {
			copyFile(srcPath, dstPath)
		}
	}

	// Create ZIP and tar.gz
	zipName := fmt.Sprintf("olaf-%s.zip", bundleName)
	tgzName := fmt.Sprintf("olaf-%s.tar.gz", bundleName)
	zipPath := filepath.Join(outDir, zipName)
	tgzPath := filepath.Join(outDir, tgzName)

	// Create ZIP
	if err := createZipArchive(staging, zipPath); err != nil {
		return nil, fmt.Errorf("failed to create zip: %w", err)
	}

	// Create tar.gz
	if err := createTarGzArchive(staging, tgzPath); err != nil {
		return nil, fmt.Errorf("failed to create tar.gz: %w", err)
	}

	return []string{zipPath, tgzPath}, nil
}

// createZipArchive creates a ZIP file from the source directory
func createZipArchive(sourceDir, zipPath string) error {
	zipFile, err := os.Create(zipPath)
	if err != nil {
		return err
	}
	defer zipFile.Close()

	archive := zip.NewWriter(zipFile)
	defer archive.Close()

	return filepath.Walk(sourceDir, func(path string, info os.FileInfo, err error) error {
		if err != nil {
			return err
		}
		if info.IsDir() {
			return nil
		}

		relPath, err := filepath.Rel(sourceDir, path)
		if err != nil {
			return err
		}

		writer, err := archive.Create(filepath.ToSlash(relPath))
		if err != nil {
			return err
		}

		file, err := os.Open(path)
		if err != nil {
			return err
		}
		defer file.Close()

		_, err = io.Copy(writer, file)
		return err
	})
}

// createTarGzArchive creates a tar.gz file from the source directory
func createTarGzArchive(sourceDir, tgzPath string) error {
	tgzFile, err := os.Create(tgzPath)
	if err != nil {
		return err
	}
	defer tgzFile.Close()

	gzWriter := gzip.NewWriter(tgzFile)
	defer gzWriter.Close()

	tarWriter := tar.NewWriter(gzWriter)
	defer tarWriter.Close()

	return filepath.Walk(sourceDir, func(path string, info os.FileInfo, err error) error {
		if err != nil {
			return err
		}

		header, err := tar.FileInfoHeader(info, "")
		if err != nil {
			return err
		}

		relPath, err := filepath.Rel(sourceDir, path)
		if err != nil {
			return err
		}
		header.Name = filepath.ToSlash(relPath)

		if err := tarWriter.WriteHeader(header); err != nil {
			return err
		}

		if !info.IsDir() {
			file, err := os.Open(path)
			if err != nil {
				return err
			}
			defer file.Close()

			_, err = io.Copy(tarWriter, file)
			return err
		}

		return nil
	})
}

// generateDistributionManifest creates distribution-manifest.json with SHA256 checksums
func generateDistributionManifest(bundlePaths []string, manifestPath string, verbose bool) error {
	type BundleEntry struct {
		Name      string `json:"name"`
		SHA256    string `json:"sha256"`
		Timestamp string `json:"timestamp"`
	}

	type Manifest struct {
		Bundles []BundleEntry `json:"bundles"`
	}

	manifest := Manifest{
		Bundles: make([]BundleEntry, 0, len(bundlePaths)),
	}

	timestamp := time.Now().UTC().Format(time.RFC3339)

	for _, bundlePath := range bundlePaths {
		// Calculate SHA256
		file, err := os.Open(bundlePath)
		if err != nil {
			continue
		}
		hasher := sha256.New()
		if _, err := io.Copy(hasher, file); err != nil {
			file.Close()
			continue
		}
		file.Close()

		manifest.Bundles = append(manifest.Bundles, BundleEntry{
			Name:      filepath.Base(bundlePath),
			SHA256:    fmt.Sprintf("%x", hasher.Sum(nil)),
			Timestamp: timestamp,
		})
	}

	data, err := json.MarshalIndent(manifest, "", "  ")
	if err != nil {
		return err
	}

	return os.WriteFile(manifestPath, data, 0644)
}

// RepoInfo holds information about discovered repositories
type RepoInfo struct {
	Path         string
	HasOlaf      bool
	LastModified string
}

// handleDistribute finds all Git repositories and allows distributing OLAF to selected ones
func handleDistribute(args []string) {
	defer func() {
		if r := recover(); r != nil {
			fmt.Fprintf(os.Stderr, "Error in distribute: %v\n", r)
		}
	}()
	
	fs := flag.NewFlagSet("distribute", flag.ExitOnError)
	searchPath := fs.String("path", "", "Root path to search for repositories (defaults to user's home directory)")
	selectFlag := fs.String("select", "core", "Comma-separated collection IDs to install (default: core)")
	verbose := fs.Bool("verbose", false, "Verbose output")
	help := fs.Bool("help", false, "Show help for distribute")
	fs.Usage = func() {
		fmt.Fprintf(os.Stderr, "Usage: olaf distribute [flags]\n")
		fmt.Fprintf(os.Stderr, "  Discovers Git repositories and allows installing/updating OLAF in selected repos\n\n")
		fs.PrintDefaults()
	}
	_ = fs.Parse(args)
	if *help {
		fs.Usage()
		return
	}

	// Determine search path
	root := *searchPath
	if root == "" {
		home, err := os.UserHomeDir()
		if err != nil {
			fmt.Fprintf(os.Stderr, "Error: could not determine home directory: %v\n", err)
			return
		}
		root = home
	}

	fmt.Printf("Searching for Git repositories in: %s\n", root)
	fmt.Println("(This may take a moment...)")

	// Find all repositories
	repos := findGitRepositories(root, *verbose)
	
	if *verbose {
		fmt.Printf("[DEBUG] Found %d repositories\n", len(repos))
	}
	
	if len(repos) == 0 {
		fmt.Println("No Git repositories found.")
		return
	}

	// Display repositories with status
	fmt.Printf("\nFound %d repositories:\n\n", len(repos))
	for i, repo := range repos {
		status := "Not installed"
		if repo.HasOlaf {
			status = fmt.Sprintf("✓ Installed (last modified: %s)", repo.LastModified)
		}
		fmt.Printf("  [%d] %s\n      %s\n", i+1, repo.Path, status)
	}

	// Prompt for selection
	fmt.Println("\nEnter repository numbers to install/update OLAF (comma-separated), or 'all' for all repositories:")
	fmt.Print("> ")
	
	scanner := bufio.NewScanner(os.Stdin)
	if !scanner.Scan() {
		return
	}
	
	input := strings.TrimSpace(scanner.Text())
	if input == "" {
		fmt.Println("No repositories selected.")
		return
	}

	var selected []RepoInfo
	if strings.ToLower(input) == "all" {
		selected = repos
	} else {
		// Parse comma-separated numbers
		parts := strings.Split(input, ",")
		seen := make(map[int]bool)
		for _, part := range parts {
			part = strings.TrimSpace(part)
			if part == "" {
				continue
			}
			num := 0
			if _, err := fmt.Sscanf(part, "%d", &num); err == nil {
				if num >= 1 && num <= len(repos) && !seen[num] {
					selected = append(selected, repos[num-1])
					seen[num] = true
				}
			}
		}
	}

	if len(selected) == 0 {
		fmt.Println("No valid repositories selected.")
		return
	}

	fmt.Printf("\nWill install/update OLAF in %d repositories:\n", len(selected))
	for _, repo := range selected {
		fmt.Printf("  - %s\n", repo.Path)
	}

	// Confirm
	fmt.Print("\nProceed? (y/n): ")
	if !scanner.Scan() {
		return
	}
	confirm := strings.ToLower(strings.TrimSpace(scanner.Text()))
	if confirm != "y" && confirm != "yes" {
		fmt.Println("Cancelled.")
		return
	}

	// Install/update in each selected repository
	fmt.Println("\nProcessing repositories...")
	successCount := 0
	for i, repo := range selected {
		fmt.Printf("\n[%d/%d] %s\n", i+1, len(selected), repo.Path)
		
		// Change to repository directory
		if err := os.Chdir(repo.Path); err != nil {
			fmt.Fprintf(os.Stderr, "  ✗ Error: could not change to directory: %v\n", err)
			continue
		}

		// Run olaf install in the repository
		action := "Installing"
		if repo.HasOlaf {
			action = "Updating"
		}
		fmt.Printf("  %s OLAF...\n", action)
		
		// Execute install command by calling the install logic directly
		// Reset flags for install command
		oldArgs := os.Args
		os.Args = []string{"olaf", "install"}
		flag.CommandLine = flag.NewFlagSet(os.Args[0], flag.ExitOnError)
		
		// Set up install flags with defaults
		flag.Usage = func() {
			fmt.Fprintln(os.Stderr, "Usage: olaf install [flags]")
			flag.PrintDefaults()
		}
		
		// This will trigger the install flow
		// We need to call the main install logic here
		// For now, let's use exec to call olaf install
		exePath, err := os.Executable()
		if err != nil {
			fmt.Fprintf(os.Stderr, "  ✗ Error: could not get executable path: %v\n", err)
			os.Args = oldArgs
			continue
		}
		
		// Build install command with non-interactive mode
		installArgs := []string{"install", "--non-interactive", "--select", *selectFlag}
		if *verbose {
			fmt.Printf("  Running: %s %v\n", exePath, installArgs)
		}
		
		cmd := exec.Command(exePath, installArgs...)
		cmd.Dir = repo.Path
		cmd.Stdout = os.Stdout
		cmd.Stderr = os.Stderr
		
		if err := cmd.Run(); err != nil {
			fmt.Fprintf(os.Stderr, "  ✗ Error: installation failed: %v\n", err)
			os.Args = oldArgs
			continue
		}
		
		os.Args = oldArgs
		fmt.Println("  ✓ Success")
		successCount++
	}

	fmt.Printf("\n✓ Completed: %d/%d repositories processed successfully\n", successCount, len(selected))
}

// findGitRepositories recursively searches for Git repositories
func findGitRepositories(root string, verbose bool) []RepoInfo {
	var repos []RepoInfo
	var mu sync.Mutex
	var scannedDirs int
	var lastPrint time.Time
	
	// Walk the directory tree
	err := filepath.Walk(root, func(path string, info os.FileInfo, err error) error {
		if err != nil {
			if verbose {
				fmt.Fprintf(os.Stderr, "[WARN] Error accessing %s: %v\n", path, err)
			}
			return nil // Skip inaccessible directories
		}

		// Show progress periodically
		if info.IsDir() {
			scannedDirs++
			if time.Since(lastPrint) > 500*time.Millisecond {
				fmt.Printf("\rScanning... %d directories checked, %d repos found", scannedDirs, len(repos))
				lastPrint = time.Now()
			}
			
			// Check if this directory itself is a Git repository
			gitPath := filepath.Join(path, ".git")
			if gitStat, err := os.Stat(gitPath); err == nil && gitStat.IsDir() {
				// This is a repository root, add it to our list
				queryIndexPath := filepath.Join(path, ".olaf", "core", "reference", "query-competency-index.md")
				
				repoInfo := RepoInfo{
					Path:    path,
					HasOlaf: false,
				}
				
				// Check if OLAF is installed by looking for query-competency-index.md
				if stat, err := os.Stat(queryIndexPath); err == nil {
					repoInfo.HasOlaf = true
					repoInfo.LastModified = stat.ModTime().Format("2006-01-02 15:04")
				}
				
				mu.Lock()
				repos = append(repos, repoInfo)
				mu.Unlock()
				
				// Still walk into this repo to find nested repos
				// but skip if it's not a directory we want to search
			}
		}

		// Skip hidden directories except .git itself
		if info.IsDir() && strings.HasPrefix(info.Name(), ".") && info.Name() != ".git" {
			return filepath.SkipDir
		}

		// Skip common large directories
		if info.IsDir() {
			lower := strings.ToLower(info.Name())
			if lower == "node_modules" || lower == "vendor" || lower == "target" || 
			   lower == "build" || lower == "dist" || lower == ".venv" || lower == "venv" ||
			   lower == ".git" {  // Skip .git directories to avoid descending into them
				return filepath.SkipDir
			}
		}

		return nil
	})

	if err != nil && verbose {
		fmt.Fprintf(os.Stderr, "[WARN] Error during repository search: %v\n", err)
	}

	// Clear the progress line
	fmt.Printf("\r%s\r", strings.Repeat(" ", 80))

	// Sort repositories by path
	sort.Slice(repos, func(i, j int) bool {
		return repos[i].Path < repos[j].Path
	})

	return repos
}


// getCurrentRepoRef uses existing utility to get current repo info
func getCurrentRepoRef() (model.RepoRef, error) {
	var repoRef model.RepoRef
	
	// Get current remote URL using git
	cmd := exec.Command("git", "remote", "get-url", "origin")
	urlBytes, err := cmd.Output()
	if err != nil {
		return repoRef, fmt.Errorf("failed to get git remote: %v", err)
	}
	url := strings.TrimSpace(string(urlBytes))
	
	// Parse URL using existing utility
	repoRef, err = util.ParseGitHubURL(url)
	if err != nil {
		return repoRef, fmt.Errorf("failed to parse GitHub URL: %v", err)
	}
	if repoRef.Owner == "" || repoRef.Repo == "" {
		return repoRef, fmt.Errorf("invalid GitHub URL parsed: %s", url)
	}
	
	// Get current branch
	cmd = exec.Command("git", "rev-parse", "--abbrev-ref", "HEAD")
	branchBytes, err := cmd.Output()
	if err != nil {
		return repoRef, fmt.Errorf("failed to get git branch: %v", err)
	}
	
	repoRef.Branch = strings.TrimSpace(string(branchBytes))
	if repoRef.Branch == "" {
		repoRef.Branch = "main" // default fallback
	}
	
	return repoRef, nil
}

// calculateSHA256 calculates the SHA256 hash of a file
func calculateSHA256(filePath string) (string, error) {
	file, err := os.Open(filePath)
	if err != nil {
		return "", err
	}
	defer file.Close()
	
	hash := sha256.New()
	if _, err := io.Copy(hash, file); err != nil {
		return "", err
	}
	
	return fmt.Sprintf("%x", hash.Sum(nil)), nil
}

// copyFile copies a file from src to dst
func copyFile(src, dst string) error {
	srcFile, err := os.Open(src)
	if err != nil {
		return err
	}
	defer srcFile.Close()
	
	dstFile, err := os.Create(dst)
	if err != nil {
		return err
	}
	defer dstFile.Close()
	
	_, err = io.Copy(dstFile, srcFile)
	return err
}

// determineBundleType returns the bundle type based on repository and experimental setting
// Logic:
// - If experimental = true: return "experimental"
// - If OSS repo (AmadeusITGroup or Amadeus-xDLC): return "oss-stable"
// - Otherwise (enterprise): return "enterprise-stable"
func determineBundleType(owner string, experimental bool) string {
	if experimental {
		return "experimental"
	}
	
	// Check if OSS repository
	if owner == "AmadeusITGroup" || owner == "Amadeus-xDLC" {
		return "oss-stable"
	}
	
	return "enterprise-stable"
}

// downloadBundlesUsingManifest implements the smart manifest-based bundle caching
func downloadBundlesUsingManifest(repos []model.RepoRef, ext, globalDir, ghToken string, experimental bool, verbose bool) ([]string, error) {
	// Load cached manifest if exists
	cachedManifestPath := filepath.Join(globalDir, "bundle-manifest-cache.json")
	var cachedManifests []BundleManifest
	if data, err := os.ReadFile(cachedManifestPath); err == nil {
		_ = json.Unmarshal(data, &cachedManifests)
	}
	
	// Download manifests from each registry
	var newManifests []BundleManifest
	bundleFiles := []string{}
	
	for idx, rr := range repos {
		if verbose {
			fmt.Printf("[%s] [TRACE] bundle: downloading manifest from %s/%s@%s\n", ts(), rr.Owner, rr.Repo, rr.Branch)
		}
		
		// Download standard distribution manifest from registry
		manifestPath := ".olaf/bundles/distribution-manifest.json"
		manifestData, err := githubx.GetRaw(githubx.Repo{Owner: rr.Owner, Name: rr.Repo}, manifestPath, rr.Branch, ghToken)
		
		// Derive cache names based on repo info (with sanitized branch name)
		safeBranch := strings.ReplaceAll(rr.Branch, "/", "-")
		var bundleInfo *BundleInfo
		cacheName := fmt.Sprintf("bundle-%s__%s__%s-%d.%s", rr.Owner, rr.Repo, safeBranch, idx+1, ext)
		cachePath := filepath.Join(globalDir, cacheName)
		
		if err != nil {
			// Manifest missing - fall back to direct bundle download without SHA256 verification
			if verbose {
				fmt.Printf("[%s] [TRACE] bundle: manifest miss %s/%s@%s (%v), trying direct bundle download\n", ts(), rr.Owner, rr.Repo, rr.Branch, err)
			}
			
			// Try to download bundle directly
			bundleType := determineBundleType(rr.Owner, experimental)
			targetName := fmt.Sprintf("olaf-%s.%s", bundleType, ext)
			bundlePath := path.Join(".olaf", "bundles", targetName)
			if verbose {
				fmt.Printf("[%s] [TRACE] bundle: try direct download %s/%s@%s path=%s\n", ts(), rr.Owner, rr.Repo, rr.Branch, bundlePath)
			}
			
			bundleData, err := githubx.GetRaw(githubx.Repo{Owner: rr.Owner, Name: rr.Repo}, bundlePath, rr.Branch, ghToken)
			if err != nil {
				if verbose {
					fmt.Printf("[%s] [TRACE] bundle: direct download failed %s/%s@%s (%v)\n", ts(), rr.Owner, rr.Repo, rr.Branch, err)
				}
				continue
			}
			
			// Save to cache without SHA256 verification
			tmpPath := cachePath + ".tmp"
			if err := os.WriteFile(tmpPath, bundleData, 0644); err == nil {
				_ = os.Rename(tmpPath, cachePath)
				if verbose {
					fmt.Printf("[%s] [TRACE] bundle: downloaded and cached %s (%d bytes, no manifest)\n", ts(), cachePath, len(bundleData))
				}
				bundleFiles = append(bundleFiles, cachePath)
			}
			continue
		}
		
		var manifest BundleManifest
		if err := json.Unmarshal(manifestData, &manifest); err != nil {
			if verbose {
				fmt.Printf("[%s] [TRACE] bundle: manifest parse error %s/%s@%s (%v)\n", ts(), rr.Owner, rr.Repo, rr.Branch, err)
			}
			continue
		}
		
		newManifests = append(newManifests, manifest)
		
		// Find the bundle for our extension
		bundleType := determineBundleType(rr.Owner, experimental)
		targetName := fmt.Sprintf("olaf-%s.%s", bundleType, ext)
		for i, bundle := range manifest.Bundles {
			if bundle.Name == targetName {
				bundleInfo = &manifest.Bundles[i]
				break
			}
		}
		
		if bundleInfo == nil {
			if verbose {
				fmt.Printf("[%s] [TRACE] bundle: no %s bundle in manifest %s/%s@%s\n", ts(), ext, rr.Owner, rr.Repo, rr.Branch)
			}
			continue
		}
		
		// Check if we need to download or can use cache
		needsDownload := true
		if idx < len(cachedManifests) {
			// Compare with cached manifest
			for _, cachedBundle := range cachedManifests[idx].Bundles {
				if cachedBundle.Name == targetName && cachedBundle.SHA256 == bundleInfo.SHA256 {
					// SHA256 matches, check if file exists
					if fi, err := os.Stat(cachePath); err == nil && fi.Size() > 0 {
						needsDownload = false
						if verbose {
							fmt.Printf("[%s] [TRACE] bundle: using cached %s (SHA256 match)\n", ts(), cachePath)
						}
						break
					}
				}
			}
		}
		
		if needsDownload {
			// Download the bundle
			bundlePath := path.Join(".olaf", "bundles", bundleInfo.Name)
			if verbose {
				fmt.Printf("[%s] [TRACE] bundle: downloading %s/%s@%s path=%s\n", ts(), rr.Owner, rr.Repo, rr.Branch, bundlePath)
			}
			
			bundleData, err := githubx.GetRaw(githubx.Repo{Owner: rr.Owner, Name: rr.Repo}, bundlePath, rr.Branch, ghToken)
			if err != nil {
				if verbose {
					fmt.Printf("[%s] [TRACE] bundle: download failed %s/%s@%s (%v)\n", ts(), rr.Owner, rr.Repo, rr.Branch, err)
				}
				continue
			}
			
			// Verify SHA256
			hash := sha256.New()
			hash.Write(bundleData)
			downloadedSHA := fmt.Sprintf("%x", hash.Sum(nil))
			if downloadedSHA != bundleInfo.SHA256 {
				if verbose {
					fmt.Printf("[%s] [TRACE] bundle: SHA256 mismatch %s (expected %s, got %s)\n", ts(), bundlePath, bundleInfo.SHA256, downloadedSHA)
				}
				continue
			}
			
			// Save to cache
			tmpPath := cachePath + ".tmp"
			if err := os.WriteFile(tmpPath, bundleData, 0644); err == nil {
				_ = os.Rename(tmpPath, cachePath)
				if verbose {
					fmt.Printf("[%s] [TRACE] bundle: downloaded and cached %s (%d bytes)\n", ts(), cachePath, len(bundleData))
				}
			}
		}
		
		bundleFiles = append(bundleFiles, cachePath)
	}
	
	// Save updated manifest cache
	if len(newManifests) > 0 {
		if data, err := json.MarshalIndent(newManifests, "", "  "); err == nil {
			_ = os.WriteFile(cachedManifestPath, data, 0644)
		}
	}
	
	// Clean up bundles with higher indices than what we have
	cleanupHigherIndexBundles(globalDir, len(repos), ext, verbose)
	
	return bundleFiles, nil
}

// cleanupHigherIndexBundles removes cached bundles with indices higher than maxIndex
func cleanupHigherIndexBundles(globalDir string, maxIndex int, ext string, verbose bool) {
	// Look for bundle files with index > maxIndex
	entries, err := os.ReadDir(globalDir)
	if err != nil {
		return
	}
	
	for _, entry := range entries {
		if entry.IsDir() {
			continue
		}
		
		name := entry.Name()
		// Match pattern: bundle-*-{index}.{ext}
		if strings.HasPrefix(name, "bundle-") && strings.HasSuffix(name, "."+ext) {
			// Extract index
			parts := strings.Split(name, "-")
			if len(parts) >= 4 {
				lastPart := parts[len(parts)-1] // "{index}.{ext}"
				indexPart := strings.TrimSuffix(lastPart, "."+ext)
				if index, err := strconv.Atoi(indexPart); err == nil && index > maxIndex {
					fullPath := filepath.Join(globalDir, name)
					if err := os.Remove(fullPath); err == nil && verbose {
						fmt.Printf("[%s] [TRACE] bundle: cleaned up obsolete %s (index %d > %d)\n", ts(), name, index, maxIndex)
					}
				}
			}
		}
	}
}

// findLatestBundle searches for the bundle file with -latest suffix in the bundles directory
// Returns the relative path to the latest bundle file, or empty string if none found
func findLatestBundle(repo githubx.Repo, branch, ext, token string) (string, error) {
	bundlesDir := ".olaf/bundles"
	entries, err := githubx.ListDir(repo, bundlesDir, branch, token)
	if err != nil {
		return "", err
	}
	
	targetName := fmt.Sprintf("olaf.bundle-latest.%s", ext)
	
	for _, entry := range entries {
		if entry.Type == "file" && entry.Name == targetName {
			return path.Join(bundlesDir, entry.Name), nil
		}
	}
	
	return "", fmt.Errorf("no latest bundle file found (looking for %s)", targetName)
}

// extractZip extracts a zip archive into dest directory
func extractZip(zipPath, dest string) error {
	r, err := zip.OpenReader(zipPath)
	if err != nil {
		return err
	}
	defer r.Close()
	for _, f := range r.File {
		fp := filepath.Join(dest, f.Name)
		if f.FileInfo().IsDir() {
			if err := os.MkdirAll(fp, 0o755); err != nil {
				return err
			}
			continue
		}
		if err := os.MkdirAll(filepath.Dir(fp), 0o755); err != nil {
			return err
		}
		rc, err := f.Open()
		if err != nil {
			return err
		}
		func() {
			defer rc.Close()
			w, err := os.OpenFile(fp, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0o644)
			if err != nil {
				rc.Close()
				return
			}
			defer w.Close()
			_, _ = io.Copy(w, rc)
		}()
	}
	return nil
}

// extractTarGz extracts a .tar.gz archive into dest directory
func extractTarGz(tgzPath, dest string) error {
	f, err := os.Open(tgzPath)
	if err != nil {
		return err
	}
	defer f.Close()
	gz, err := gzip.NewReader(f)
	if err != nil {
		return err
	}
	defer gz.Close()
	tr := tar.NewReader(gz)
	for {
		hdr, err := tr.Next()
		if err == io.EOF {
			break
		}
		if err != nil {
			return err
		}
		fp := filepath.Join(dest, hdr.Name)
		switch hdr.Typeflag {
		case tar.TypeDir:
			if err := os.MkdirAll(fp, 0o755); err != nil {
				return err
			}
		case tar.TypeReg:
			if err := os.MkdirAll(filepath.Dir(fp), 0o755); err != nil {
				return err
			}
			w, err := os.OpenFile(fp, os.O_CREATE|os.O_WRONLY|os.O_TRUNC, 0o644)
			if err != nil {
				return err
			}
			if _, err := io.Copy(w, tr); err != nil {
				_ = w.Close()
				return err
			}
			_ = w.Close()
		default:
			// ignore other types (symlinks, etc.) for simplicity
		}
	}
	return nil
}
