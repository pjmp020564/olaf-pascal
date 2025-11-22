package collections

import (
    "encoding/json"
    "fmt"
    "os"
    "strings"
)

// RepoRef is a minimal repo reference for precedence resolution
 type RepoRef struct {
	Owner  string
	Repo   string
	Branch string
}

// Resolve applies precedence across repos (first wins) and returns selected collections and their source repo.
// If preferredBranch is provided, try that branch first for each repo, then the repo's resolved branch.
func Resolve(repos []RepoRef, token string, localFallbackPath string, verbose bool, preferredBranch string) (map[string]Collection, map[string]RepoRef, error) {
	result := map[string]Collection{}
	byRepo := map[string]RepoRef{}
	// Try remote for each repo first
	for _, rr := range repos {
		tried := false
		// Build branch attempt order
		attempts := []string{}
		if strings.TrimSpace(preferredBranch) != "" { attempts = append(attempts, preferredBranch) }
		if strings.TrimSpace(rr.Branch) != "" && rr.Branch != preferredBranch { attempts = append(attempts, rr.Branch) }
		if len(attempts) == 0 { attempts = []string{""} }
		var cf *CollectionsFile
		var err error
		var usedBranch string
		for _, br := range attempts {
			tried = true
			cf, err = FetchCollectionsForRepo(rr.Owner, rr.Repo, br, token, "", verbose)
			if err == nil { usedBranch = br; break }
		}
		if err != nil {
			if verbose {
				if tried {
					fmt.Printf("[trace] collections: skip %s/%s (branches tried: %v): %v\n", rr.Owner, rr.Repo, attempts, err)
				} else {
					fmt.Printf("[trace] collections: skip %s/%s: %v\n", rr.Owner, rr.Repo, err)
				}
			}
			continue
		}
		for _, c := range cf.Collections {
			if _, exists := result[c.ID]; exists {
				continue
			}
			result[c.ID] = c
			byRepo[c.ID] = RepoRef{Owner: rr.Owner, Repo: rr.Repo, Branch: usedBranch}
		}
	}
	
	// Always try local collections if path provided (as lowest precedence)
	// This allows local custom competency packs to be included alongside remote repos
	if strings.TrimSpace(localFallbackPath) != "" {
		if verbose {
			fmt.Printf("[trace] collections: LOCAL %s\n", localFallbackPath)
		}
		if b, err := os.ReadFile(localFallbackPath); err == nil {
			var cf CollectionsFile
			if e := json.Unmarshal(b, &cf); e == nil {
				for _, c := range cf.Collections {
					if _, exists := result[c.ID]; exists {
						if verbose {
							fmt.Printf("[trace] collections: LOCAL skip %s (already in result from remote)\n", c.ID)
						}
						continue
					}
					result[c.ID] = c
					byRepo[c.ID] = RepoRef{Owner: "local", Repo: "custom", Branch: ""}
					if verbose {
						fmt.Printf("[trace] collections: LOCAL added %s (%s)\n", c.ID, c.Name)
					}
				}
			} else if verbose {
				fmt.Printf("[trace] collections: LOCAL miss %s (invalid JSON)\n", localFallbackPath)
			}
		} else if verbose {
			fmt.Printf("[trace] collections: LOCAL miss %s (read error: %v)\n", localFallbackPath, err)
		}
	}
	
	if len(result) == 0 {
		return nil, nil, fmt.Errorf("no collections discovered")
	}
	return result, byRepo, nil
}

