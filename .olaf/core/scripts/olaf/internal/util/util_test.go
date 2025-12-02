package util

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"

	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)

func TestParseGitHubURL_ShortAndFullFormats(t *testing.T) {
	t.Run("short without branch", func(t *testing.T) {
		ref, err := ParseGitHubURL("owner/repo")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if ref.URL != "https://github.com/owner/repo" {
			t.Fatalf("URL = %q, want %q", ref.URL, "https://github.com/owner/repo")
		}
		if ref.Owner != "owner" || ref.Repo != "repo" {
			t.Fatalf("Owner/Repo = %s/%s, want owner/repo", ref.Owner, ref.Repo)
		}
		if ref.Branch != "" {
			t.Fatalf("Branch = %q, want empty", ref.Branch)
		}
	})

	t.Run("short with branch", func(t *testing.T) {
		ref, err := ParseGitHubURL("owner/repo@feature")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if ref.URL != "https://github.com/owner/repo" {
			t.Fatalf("URL = %q, want %q", ref.URL, "https://github.com/owner/repo")
		}
		if ref.Branch != "feature" {
			t.Fatalf("Branch = %q, want %q", ref.Branch, "feature")
		}
	})

	t.Run("full url no branch", func(t *testing.T) {
		ref, err := ParseGitHubURL("https://github.com/owner/repo")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if ref.URL != "https://github.com/owner/repo" {
			t.Fatalf("URL = %q, want %q", ref.URL, "https://github.com/owner/repo")
		}
		if ref.Owner != "owner" || ref.Repo != "repo" {
			t.Fatalf("Owner/Repo = %s/%s, want owner/repo", ref.Owner, ref.Repo)
		}
		if ref.Branch != "" {
			t.Fatalf("Branch = %q, want empty", ref.Branch)
		}
	})

	t.Run("full url with .git and branch", func(t *testing.T) {
		ref, err := ParseGitHubURL("https://github.com/owner/repo.git@dev")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if ref.URL != "https://github.com/owner/repo.git" {
			t.Fatalf("URL = %q, want %q", ref.URL, "https://github.com/owner/repo.git")
		}
		if ref.Owner != "owner" || ref.Repo != "repo" {
			t.Fatalf("Owner/Repo = %s/%s, want owner/repo", ref.Owner, ref.Repo)
		}
		if ref.Branch != "dev" {
			t.Fatalf("Branch = %q, want %q", ref.Branch, "dev")
		}
	})

	t.Run("invalid input", func(t *testing.T) {
		if _, err := ParseGitHubURL("invalid"); err == nil {
			t.Fatalf("expected error for invalid input, got nil")
		}
	})
}

func TestRawURL(t *testing.T) {
	ref := model.RepoRef{Owner: "owner", Repo: "repo"}
	got := RawURL(ref, "main", "path/../to/file.json")
	want := "https://raw.githubusercontent.com/owner/repo/main/to/file.json"
	if got != want {
		t.Fatalf("RawURL() = %q, want %q", got, want)
	}
}

func withEnv(key, value string, fn func()) {
	old, had := os.LookupEnv(key)
	if err := os.Setenv(key, value); err != nil {
		panic(err)
	}
	defer func() {
		if !had {
			_ = os.Unsetenv(key)
		} else {
			_ = os.Setenv(key, old)
		}
	}()
	fn()
}

func TestResolveTokenPrecedence(t *testing.T) {
	t.Run("flag value wins", func(t *testing.T) {
		withEnv("GITHUB_TOKEN", "env-gh", func() {
			withEnv("GH_TOKEN", "env-gh-alt", func() {
				got := ResolveToken("flag-value")
				if got != "flag-value" {
					t.Fatalf("ResolveToken(flag) = %q, want %q", got, "flag-value")
				}
			})
		})
	})

	t.Run("GITHUB_TOKEN over GH_TOKEN", func(t *testing.T) {
		withEnv("GITHUB_TOKEN", "env-gh", func() {
			withEnv("GH_TOKEN", "env-gh-alt", func() {
				got := ResolveToken("")
				if got != "env-gh" {
					t.Fatalf("ResolveToken() = %q, want %q", got, "env-gh")
				}
			})
		})
	})

	t.Run("GH_TOKEN when GITHUB_TOKEN empty", func(t *testing.T) {
		withEnv("GITHUB_TOKEN", "", func() {
			withEnv("GH_TOKEN", "env-gh-alt", func() {
				got := ResolveToken("")
				if got != "env-gh-alt" {
					t.Fatalf("ResolveToken() = %q, want %q", got, "env-gh-alt")
				}
			})
		})
	})

	t.Run("empty when nothing set", func(t *testing.T) {
		withEnv("GITHUB_TOKEN", "", func() {
			withEnv("GH_TOKEN", "", func() {
				got := ResolveToken("")
				if got != "" {
					t.Fatalf("ResolveToken() = %q, want empty", got)
				}
			})
		})
	})
}

func TestSameRepo(t *testing.T) {
	a := model.RepoRef{Owner: "owner", Repo: "repo"}
	b := model.RepoRef{Owner: "owner", Repo: "repo"}
	c := model.RepoRef{Owner: "other", Repo: "repo"}

	if !SameRepo(a, b) {
		t.Fatalf("SameRepo(a,b) = false, want true")
	}
	if SameRepo(a, c) {
		t.Fatalf("SameRepo(a,c) = true, want false")
	}
}

func TestURLExists(t *testing.T) {
	t.Run("returns true for 2xx", func(t *testing.T) {
		server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			w.WriteHeader(http.StatusOK)
		}))
		defer server.Close()

		if got := URLExists(server.URL); !got {
			t.Fatalf("URLExists(%q) = false, want true", server.URL)
		}
	})

	t.Run("returns false for non-2xx", func(t *testing.T) {
		server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			w.WriteHeader(http.StatusNotFound)
		}))
		defer server.Close()

		if got := URLExists(server.URL); got {
			t.Fatalf("URLExists(%q) = true, want false", server.URL)
		}
	})
}

func TestFetchJSON(t *testing.T) {
	t.Run("success unmarshals body", func(t *testing.T) {
		server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			w.Header().Set("Content-Type", "application/json")
			_ = json.NewEncoder(w).Encode(map[string]string{"k": "v"})
		}))
		defer server.Close()

		var out map[string]string
		if err := FetchJSON(server.URL, &out); err != nil {
			t.Fatalf("FetchJSON() error = %v, want nil", err)
		}
		if out["k"] != "v" {
			t.Fatalf("FetchJSON() decoded %v, want k=v", out)
		}
	})

	t.Run("non-2xx returns error", func(t *testing.T) {
		server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			w.WriteHeader(http.StatusInternalServerError)
		}))
		defer server.Close()

		var out map[string]string
		if err := FetchJSON(server.URL, &out); err == nil {
			t.Fatalf("FetchJSON() error = nil, want non-nil for 5xx status")
		}
	})
}

func TestFindFileUpwards(t *testing.T) {
	tmpDir, err := os.MkdirTemp("", "findfileupwards-*")
	if err != nil {
		t.Fatalf("MkdirTemp: %v", err)
	}
	defer os.RemoveAll(tmpDir)

	// Layout: tmpDir/.git, tmpDir/a/b (cwd)
	gitDir := filepath.Join(tmpDir, ".git")
	if err := os.Mkdir(gitDir, 0o755); err != nil {
		t.Fatalf("Mkdir .git: %v", err)
	}
	innerDir := filepath.Join(tmpDir, "a", "b")
	if err := os.MkdirAll(innerDir, 0o755); err != nil {
		t.Fatalf("MkdirAll inner: %v", err)
	}

	origWD, err := os.Getwd()
	if err != nil {
		t.Fatalf("Getwd: %v", err)
	}
	defer func() {
		_ = os.Chdir(origWD)
	}()

	if err := os.Chdir(innerDir); err != nil {
		t.Fatalf("Chdir: %v", err)
	}

	pathFound, ok := FindFileUpwards(".git", 5)
	if !ok {
		t.Fatalf("FindFileUpwards returned ok=false, want true")
	}
	if pathFound != gitDir {
		t.Fatalf("FindFileUpwards path = %q, want %q", pathFound, gitDir)
	}
}
