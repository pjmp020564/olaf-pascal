package githubx

import (
	"io"
	"net/http"
	"os"
	"strings"
	"testing"
)

type roundTripperFunc func(*http.Request) (*http.Response, error)

func (f roundTripperFunc) RoundTrip(r *http.Request) (*http.Response, error) {
	return f(r)
}

// withStubHTTPClient replaces http.DefaultClient with a client that uses the
// provided RoundTripper for the duration of the test callback.
func withStubHTTPClient(t *testing.T, rt roundTripperFunc, test func()) {
	t.Helper()
	original := http.DefaultClient
	t.Cleanup(func() { http.DefaultClient = original })

	http.DefaultClient = &http.Client{Transport: rt}

	test()
}

func TestResolveToken_FlagOverridesEnv(t *testing.T) {
	prevGitHub := os.Getenv("GITHUB_TOKEN")
	prevGh := os.Getenv("GH_TOKEN")
	defer func() {
		_ = os.Setenv("GITHUB_TOKEN", prevGitHub)
		_ = os.Setenv("GH_TOKEN", prevGh)
	}()

	_ = os.Setenv("GITHUB_TOKEN", "env-token")
	_ = os.Setenv("GH_TOKEN", "gh-token")

	got := ResolveToken("flag-token")
	if got != "flag-token" {
		t.Fatalf("expected flag token to win, got %q", got)
	}
}

func TestResolveToken_EnvFallbackOrder(t *testing.T) {
	prevGitHub := os.Getenv("GITHUB_TOKEN")
	prevGh := os.Getenv("GH_TOKEN")
	defer func() {
		_ = os.Setenv("GITHUB_TOKEN", prevGitHub)
		_ = os.Setenv("GH_TOKEN", prevGh)
	}()

	_ = os.Setenv("GITHUB_TOKEN", "env-token")
	_ = os.Setenv("GH_TOKEN", "gh-token")

	if got := ResolveToken(""); got != "env-token" {
		t.Fatalf("expected GITHUB_TOKEN to be used first, got %q", got)
	}

	_ = os.Setenv("GITHUB_TOKEN", "")
	if got := ResolveToken(""); got != "gh-token" {
		t.Fatalf("expected GH_TOKEN fallback, got %q", got)
	}

	_ = os.Setenv("GH_TOKEN", "")
	if got := ResolveToken(""); got != "" {
		t.Fatalf("expected empty token when no flag/env set, got %q", got)
	}
}

func TestDefaultBranch_MissingToken(t *testing.T) {
	if _, err := DefaultBranch(Repo{Owner: "o", Name: "r"}, ""); err == nil {
		t.Fatalf("expected error for missing token")
	}
}

func TestDefaultBranch_Success(t *testing.T) {
	rt := roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		if !strings.Contains(req.URL.String(), "/repos/o/r") {
			t.Fatalf("unexpected URL: %s", req.URL.String())
		}
		body := io.NopCloser(strings.NewReader(`{"default_branch":"main"}`))
		return &http.Response{StatusCode: 200, Body: body}, nil
	})
	withStubHTTPClient(t, rt, func() {
		branch, err := DefaultBranch(Repo{Owner: "o", Name: "r"}, "token")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if branch != "main" {
			t.Fatalf("expected \"main\", got %q", branch)
		}
	})
}

func TestDefaultBranch_Non2xx(t *testing.T) {
	rt := roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 404, Body: io.NopCloser(strings.NewReader(""))}, nil
	})
	withStubHTTPClient(t, rt, func() {
		_, err := DefaultBranch(Repo{Owner: "o", Name: "r"}, "token")
		if err == nil {
			t.Fatalf("expected error for non-2xx status")
		}
	})
}

func TestRepoExists_MissingOwnerOrName(t *testing.T) {
	if _, err := RepoExists(Repo{}, "token"); err == nil {
		t.Fatalf("expected error for missing owner and repo")
	}
}

func TestRepoExists_StatusCodes(t *testing.T) {
	// 200 -> exists
	rt := roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 200, Body: io.NopCloser(strings.NewReader(""))}, nil
	})
	withStubHTTPClient(t, rt, func() {
		ok, err := RepoExists(Repo{Owner: "o", Name: "r"}, "token")
		if err != nil || !ok {
			t.Fatalf("expected repo to exist, ok=%v err=%v", ok, err)
		}
	})

	// 404 -> not exists
	rt = roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 404, Body: io.NopCloser(strings.NewReader(""))}, nil
	})
	withStubHTTPClient(t, rt, func() {
		ok, err := RepoExists(Repo{Owner: "o", Name: "r"}, "token")
		if err != nil || ok {
			t.Fatalf("expected repo to be missing without error, ok=%v err=%v", ok, err)
		}
	})

	// 500 -> error
	rt = roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 500, Body: io.NopCloser(strings.NewReader(""))}, nil
	})
	withStubHTTPClient(t, rt, func() {
		ok, err := RepoExists(Repo{Owner: "o", Name: "r"}, "token")
		if err == nil || ok {
			t.Fatalf("expected error for 5xx status, ok=%v err=%v", ok, err)
		}
	})
}

func TestBranchExists_ValidationAndStatusCodes(t *testing.T) {
	if _, err := BranchExists(Repo{Owner: "o", Name: "r"}, "", "token"); err == nil {
		t.Fatalf("expected error for empty branch")
	}

	// 200 -> exists
	rt := roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 200, Body: io.NopCloser(strings.NewReader(""))}, nil
	})
	withStubHTTPClient(t, rt, func() {
		ok, err := BranchExists(Repo{Owner: "o", Name: "r"}, "main", "token")
		if err != nil || !ok {
			t.Fatalf("expected branch to exist, ok=%v err=%v", ok, err)
		}
	})

	// 404 -> not exists
	rt = roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 404, Body: io.NopCloser(strings.NewReader(""))}, nil
	})
	withStubHTTPClient(t, rt, func() {
		ok, err := BranchExists(Repo{Owner: "o", Name: "r"}, "feature", "token")
		if err != nil || ok {
			t.Fatalf("expected branch to be missing without error, ok=%v err=%v", ok, err)
		}
	})

	// 500 -> error
	rt = roundTripperFunc(func(req *http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 500, Body: io.NopCloser(strings.NewReader(""))}, nil
	})
	withStubHTTPClient(t, rt, func() {
		ok, err := BranchExists(Repo{Owner: "o", Name: "r"}, "bugfix", "token")
		if err == nil || ok {
			t.Fatalf("expected error for 5xx status, ok=%v err=%v", ok, err)
		}
	})
}
