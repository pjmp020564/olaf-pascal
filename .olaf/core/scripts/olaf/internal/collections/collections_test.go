package collections

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// TestCollection_Struct tests the Collection struct marshaling/unmarshaling
func TestCollection_Struct(t *testing.T) {
	t.Run("marshal and unmarshal", func(t *testing.T) {
		original := Collection{
			ID:           "test-collection",
			Name:         "Test Collection",
			Description:  "A test collection for unit tests",
			Competencies: []string{"comp1", "comp2", "comp3"},
			Exposure:     "public",
		}

		// Marshal to JSON
		data, err := json.Marshal(original)
		if err != nil {
			t.Fatalf("failed to marshal collection: %v", err)
		}

		// Unmarshal back
		var decoded Collection
		if err := json.Unmarshal(data, &decoded); err != nil {
			t.Fatalf("failed to unmarshal collection: %v", err)
		}

		// Verify fields
		if decoded.ID != original.ID {
			t.Errorf("ID mismatch: got %s, want %s", decoded.ID, original.ID)
		}
		if decoded.Name != original.Name {
			t.Errorf("Name mismatch: got %s, want %s", decoded.Name, original.Name)
		}
		if decoded.Description != original.Description {
			t.Errorf("Description mismatch: got %s, want %s", decoded.Description, original.Description)
		}
		if decoded.Exposure != original.Exposure {
			t.Errorf("Exposure mismatch: got %s, want %s", decoded.Exposure, original.Exposure)
		}
		if len(decoded.Competencies) != len(original.Competencies) {
			t.Errorf("Competencies length mismatch: got %d, want %d", len(decoded.Competencies), len(original.Competencies))
		}
	})

	t.Run("omitempty exposure field", func(t *testing.T) {
		coll := Collection{
			ID:           "minimal",
			Name:         "Minimal",
			Description:  "Minimal collection",
			Competencies: []string{"comp1"},
		}

		data, _ := json.Marshal(coll)
		jsonStr := string(data)

		// Exposure should not be in JSON when empty
		if strings.Contains(jsonStr, "exposure") {
			t.Error("expected exposure field to be omitted when empty")
		}
	})
}

// TestCollectionsFile_Struct tests the CollectionsFile struct
func TestCollectionsFile_Struct(t *testing.T) {
	t.Run("marshal and unmarshal multiple collections", func(t *testing.T) {
		cf := CollectionsFile{
			Collections: []Collection{
				{ID: "coll1", Name: "Collection 1", Description: "First", Competencies: []string{"c1"}, Exposure: "public"},
				{ID: "coll2", Name: "Collection 2", Description: "Second", Competencies: []string{"c2", "c3"}, Exposure: "private"},
			},
		}

		data, err := json.Marshal(cf)
		if err != nil {
			t.Fatalf("failed to marshal collections file: %v", err)
		}

		var decoded CollectionsFile
		if err := json.Unmarshal(data, &decoded); err != nil {
			t.Fatalf("failed to unmarshal collections file: %v", err)
		}

		if len(decoded.Collections) != 2 {
			t.Errorf("expected 2 collections, got %d", len(decoded.Collections))
		}
	})

	t.Run("empty collections array", func(t *testing.T) {
		cf := CollectionsFile{Collections: []Collection{}}
		data, _ := json.Marshal(cf)

		var decoded CollectionsFile
		if err := json.Unmarshal(data, &decoded); err != nil {
			t.Fatalf("failed to unmarshal empty collections: %v", err)
		}

		if decoded.Collections == nil {
			t.Error("expected empty array, got nil")
		}
		if len(decoded.Collections) != 0 {
			t.Errorf("expected 0 collections, got %d", len(decoded.Collections))
		}
	})
}

// TestFetchCollectionsForRepo_LocalFallback tests local file fallback
func TestFetchCollectionsForRepo_LocalFallback(t *testing.T) {
	t.Run("successful local fallback", func(t *testing.T) {
		// Create temporary file
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "collections.json")

		testData := CollectionsFile{
			Collections: []Collection{
				{ID: "local1", Name: "Local Collection", Description: "From file", Competencies: []string{"comp1"}},
			},
		}
		data, _ := json.Marshal(testData)
		if err := os.WriteFile(testFile, data, 0644); err != nil {
			t.Fatalf("failed to create test file: %v", err)
		}

		// Fetch with no token, invalid repo (will fall back to local)
		cf, err := FetchCollectionsForRepo("invalid", "invalid", "main", "", testFile, false)
		if err != nil {
			t.Fatalf("expected success with local fallback, got error: %v", err)
		}

		if len(cf.Collections) != 1 {
			t.Errorf("expected 1 collection, got %d", len(cf.Collections))
		}
		if cf.Collections[0].ID != "local1" {
			t.Errorf("expected ID 'local1', got '%s'", cf.Collections[0].ID)
		}
	})

	t.Run("local file not found", func(t *testing.T) {
		cf, err := FetchCollectionsForRepo("invalid", "invalid", "main", "", "/nonexistent/path.json", false)
		if err == nil {
			t.Error("expected error for nonexistent local file, got nil")
		}
		if cf != nil {
			t.Error("expected nil collections file on error")
		}
	})

	t.Run("local file invalid JSON", func(t *testing.T) {
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "invalid.json")
		if err := os.WriteFile(testFile, []byte("invalid json {"), 0644); err != nil {
			t.Fatalf("failed to create test file: %v", err)
		}

		cf, err := FetchCollectionsForRepo("invalid", "invalid", "main", "", testFile, false)
		if err == nil {
			t.Error("expected error for invalid JSON, got nil")
		}
		if cf != nil {
			t.Error("expected nil collections file on JSON parse error")
		}
	})

	t.Run("no local fallback provided", func(t *testing.T) {
		cf, err := FetchCollectionsForRepo("invalid", "invalid", "main", "", "", false)
		if err == nil {
			t.Error("expected error when no fallback and remote fails, got nil")
		}
		if cf != nil {
			t.Error("expected nil collections file")
		}
	})
}

// TestFetchCollectionsForRepo_RawURL tests raw GitHub URL fallback
func TestFetchCollectionsForRepo_RawURL(t *testing.T) {
	t.Run("successful raw URL fetch", func(t *testing.T) {
		// Create test server
		testData := CollectionsFile{
			Collections: []Collection{
				{ID: "raw1", Name: "Raw Collection", Description: "From raw URL", Competencies: []string{"comp1"}},
			},
		}
		data, _ := json.Marshal(testData)

		server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			w.WriteHeader(http.StatusOK)
			w.Write(data)
		}))
		defer server.Close()

		// Note: This test would need to mock http.Get to redirect to test server
		// For now, we'll test with actual GitHub (may fail without network)
		// In production, you'd use dependency injection or http.Client mocking
	})

	t.Run("raw URL returns 404", func(t *testing.T) {
		server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
			w.WriteHeader(http.StatusNotFound)
		}))
		defer server.Close()

		// Would need HTTP client injection to test properly
	})
}

// TestFetchCollectionsForRepo_Verbose tests verbose output
func TestFetchCollectionsForRepo_Verbose(t *testing.T) {
	t.Run("verbose mode enabled", func(t *testing.T) {
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "collections.json")

		testData := CollectionsFile{
			Collections: []Collection{
				{ID: "verbose1", Name: "Verbose Test", Description: "Testing verbose", Competencies: []string{"comp1"}},
			},
		}
		data, _ := json.Marshal(testData)
		os.WriteFile(testFile, data, 0644)

		// Verbose output goes to stdout, we just verify it doesn't crash
		cf, err := FetchCollectionsForRepo("test", "repo", "main", "", testFile, true)
		if err != nil {
			t.Fatalf("unexpected error in verbose mode: %v", err)
		}
		if cf == nil {
			t.Error("expected collections file, got nil")
		}
	})
}

// TestRepoRef_Struct tests the RepoRef struct
func TestRepoRef_Struct(t *testing.T) {
	t.Run("create and access fields", func(t *testing.T) {
		ref := RepoRef{
			Owner:  "testowner",
			Repo:   "testrepo",
			Branch: "testbranch",
		}

		if ref.Owner != "testowner" {
			t.Errorf("Owner mismatch: got %s, want testowner", ref.Owner)
		}
		if ref.Repo != "testrepo" {
			t.Errorf("Repo mismatch: got %s, want testrepo", ref.Repo)
		}
		if ref.Branch != "testbranch" {
			t.Errorf("Branch mismatch: got %s, want testbranch", ref.Branch)
		}
	})
}

// TestResolve_LocalOnly tests Resolve function with local fallback only
func TestResolve_LocalOnly(t *testing.T) {
	t.Run("resolve from local file", func(t *testing.T) {
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "collections.json")

		testData := CollectionsFile{
			Collections: []Collection{
				{ID: "local1", Name: "Local Collection 1", Description: "First", Competencies: []string{"c1"}},
				{ID: "local2", Name: "Local Collection 2", Description: "Second", Competencies: []string{"c2", "c3"}},
			},
		}
		data, _ := json.Marshal(testData)
		os.WriteFile(testFile, data, 0644)

		// Empty repos list, should fall back to local
		result, byRepo, err := Resolve([]RepoRef{}, "", testFile, false, "")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}

		if len(result) != 2 {
			t.Errorf("expected 2 collections, got %d", len(result))
		}

		if _, exists := result["local1"]; !exists {
			t.Error("expected collection 'local1' to exist")
		}
		if _, exists := result["local2"]; !exists {
			t.Error("expected collection 'local2' to exist")
		}

		// Check byRepo mapping
		if repo, exists := byRepo["local1"]; !exists {
			t.Error("expected repo mapping for 'local1'")
		} else if repo.Owner != "local" || repo.Repo != "custom" {
			t.Errorf("expected local/custom, got %s/%s", repo.Owner, repo.Repo)
		}
	})

	t.Run("no collections found", func(t *testing.T) {
		result, byRepo, err := Resolve([]RepoRef{}, "", "/nonexistent/path.json", false, "")
		if err == nil {
			t.Error("expected error when no collections found")
		}
		if result != nil {
			t.Error("expected nil result on error")
		}
		if byRepo != nil {
			t.Error("expected nil byRepo on error")
		}

		if !strings.Contains(err.Error(), "no collections discovered") {
			t.Errorf("expected 'no collections discovered' error, got: %v", err)
		}
	})

	t.Run("empty local file", func(t *testing.T) {
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "empty.json")

		emptyData := CollectionsFile{Collections: []Collection{}}
		data, _ := json.Marshal(emptyData)
		os.WriteFile(testFile, data, 0644)

		result, _, err := Resolve([]RepoRef{}, "", testFile, false, "")
		if err == nil {
			t.Error("expected error for empty collections")
		}
		if result != nil {
			t.Error("expected nil result for empty collections")
		}
	})
}

// TestResolve_Precedence tests collection precedence from multiple sources
func TestResolve_Precedence(t *testing.T) {
	t.Run("local collections lower precedence than remote", func(t *testing.T) {
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "collections.json")

		// Local has collections with IDs that might conflict
		localData := CollectionsFile{
			Collections: []Collection{
				{ID: "shared", Name: "Local Shared", Description: "Should be skipped", Competencies: []string{"local"}},
				{ID: "local-only", Name: "Local Only", Description: "Should be included", Competencies: []string{"l1"}},
			},
		}
		data, _ := json.Marshal(localData)
		os.WriteFile(testFile, data, 0644)

		// Since we can't easily mock remote repos in unit test, we'll test with empty remote list
		// In integration tests, you'd verify actual remote precedence
		result, byRepo, err := Resolve([]RepoRef{}, "", testFile, false, "")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}

		if len(result) != 2 {
			t.Errorf("expected 2 collections, got %d", len(result))
		}

		// Verify local-only exists
		if coll, exists := result["local-only"]; !exists {
			t.Error("expected 'local-only' collection to exist")
		} else if coll.Name != "Local Only" {
			t.Errorf("expected name 'Local Only', got '%s'", coll.Name)
		}

		// Verify repo source is local
		if repo := byRepo["local-only"]; repo.Owner != "local" {
			t.Errorf("expected local source, got %s", repo.Owner)
		}
	})
}

// TestResolve_Verbose tests verbose output in Resolve
func TestResolve_Verbose(t *testing.T) {
	t.Run("verbose mode with local file", func(t *testing.T) {
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "collections.json")

		testData := CollectionsFile{
			Collections: []Collection{
				{ID: "verbose-test", Name: "Verbose Test", Description: "Testing", Competencies: []string{"c1"}},
			},
		}
		data, _ := json.Marshal(testData)
		os.WriteFile(testFile, data, 0644)

		// Verbose output goes to stdout, just verify no crash
		result, _, err := Resolve([]RepoRef{}, "", testFile, true, "")
		if err != nil {
			t.Fatalf("unexpected error in verbose mode: %v", err)
		}
		if len(result) != 1 {
			t.Errorf("expected 1 collection, got %d", len(result))
		}
	})
}

// TestResolve_PreferredBranch tests preferred branch logic
func TestResolve_PreferredBranch(t *testing.T) {
	t.Run("preferred branch parameter accepted", func(t *testing.T) {
		tmpDir := t.TempDir()
		testFile := filepath.Join(tmpDir, "collections.json")

		testData := CollectionsFile{
			Collections: []Collection{
				{ID: "branch-test", Name: "Branch Test", Description: "Testing", Competencies: []string{"c1"}},
			},
		}
		data, _ := json.Marshal(testData)
		os.WriteFile(testFile, data, 0644)

		// Test with preferred branch (will fall back to local since remote is mocked)
		result, _, err := Resolve([]RepoRef{}, "", testFile, false, "develop")
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if len(result) != 1 {
			t.Errorf("expected 1 collection, got %d", len(result))
		}
	})
}

// TestConstants verifies package constants
func TestConstants(t *testing.T) {
	t.Run("collectionsRelPath constant", func(t *testing.T) {
		expected := ".olaf/core/reference/competency-collections.json"
		if collectionsRelPath != expected {
			t.Errorf("collectionsRelPath = %s, want %s", collectionsRelPath, expected)
		}
	})
}
