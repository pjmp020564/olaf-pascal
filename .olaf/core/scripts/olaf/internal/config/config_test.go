package config

import (
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"testing"

	model "github.com/amadeus-xdlc/genai.olaf/.olaf/core/scripts/olaf/internal/model"
)

func TestLocalFallback_Success(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "registry.json")
	regIn := Registry{SecondaryRepos: []string{"https://example.com/one"}, UseOSS: true}
	data, err := json.Marshal(regIn)
	if err != nil {
		t.Fatalf("marshal: %v", err)
	}
	if err := os.WriteFile(path, data, 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}

	reg, err := LocalFallback(path)
	if err != nil {
		t.Fatalf("LocalFallback error: %v", err)
	}
	if reg == nil || len(reg.SecondaryRepos) != 1 || reg.SecondaryRepos[0] != "https://example.com/one" || !reg.UseOSS {
		t.Fatalf("unexpected registry: %+v", reg)
	}
}

func TestLocalFallback_FileNotFound(t *testing.T) {
	_, err := LocalFallback("/does/not/exist.json")
	if err == nil {
		t.Fatalf("expected error for missing file")
	}
	if !errors.Is(err, os.ErrNotExist) {
		t.Fatalf("expected os.ErrNotExist, got %v", err)
	}
}

func TestLocalFallback_InvalidJSON(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "bad.json")
	if err := os.WriteFile(path, []byte("not-json"), 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}

	_, err := LocalFallback(path)
	if err == nil {
		t.Fatalf("expected JSON unmarshal error")
	}
}

func TestSaveSeed_CreatesDirAndWritesFile(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "sub", "olaf-config.json")

	seed := model.Seed{Organization: "  org ", Repo: " repo ", Branch: " main "}
	if err := SaveSeed(path, seed); err != nil {
		t.Fatalf("SaveSeed error: %v", err)
	}

	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("ReadFile: %v", err)
	}
	var out model.Seed
	if err := json.Unmarshal(b, &out); err != nil {
		t.Fatalf("unmarshal: %v", err)
	}
	if out.Organization != "org" || out.Repo != "repo" || out.Branch != "main" {
		t.Fatalf("unexpected saved seed: %+v", out)
	}
}

func TestSaveSeed_RequiresOrgAndRepo(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "cfg.json")
	if err := SaveSeed(path, model.Seed{}); err == nil {
		t.Fatalf("expected error for missing org/repo")
	}
}

func TestLoadSeedFile_PrimaryShape(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "seed.json")
	seed := model.Seed{Organization: "Org ", Repo: " Repo ", Branch: " main "}
	b, err := json.Marshal(seed)
	if err != nil {
		t.Fatalf("marshal: %v", err)
	}
	if err := os.WriteFile(path, b, 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}

	got, err := loadSeedFile(path)
	if err != nil {
		t.Fatalf("loadSeedFile: %v", err)
	}
	if got.Organization != "Org" || got.Repo != "Repo" || got.Branch != "main" {
		t.Fatalf("unexpected seed: %+v", got)
	}
}

func TestLoadSeedFile_OlafConfigShape(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "seed.json")
	payload := map[string]any{
		"registry-repo": "https://github.com/example/olaf-registry",
		"branch":        " main ",
		"experimental":  true,
	}
	b, err := json.Marshal(payload)
	if err != nil {
		t.Fatalf("marshal: %v", err)
	}
	if err := os.WriteFile(path, b, 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}

	got, err := loadSeedFile(path)
	if err != nil {
		t.Fatalf("loadSeedFile: %v", err)
	}
	if got.Organization == "" || got.Repo == "" {
		t.Fatalf("expected parsed organization and repo, got: %+v", got)
	}
	if got.Branch != "main" {
		t.Fatalf("expected trimmed branch 'main', got %q", got.Branch)
	}
	if !got.Experimental {
		t.Fatalf("expected experimental flag to be true")
	}
}

func TestLoadSeedFile_LegacyShape(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "seed.json")
	payload := map[string]any{
		"repository": "https://github.com/example/legacy-registry",
		"branch":     " dev ",
	}
	b, err := json.Marshal(payload)
	if err != nil {
		t.Fatalf("marshal: %v", err)
	}
	if err := os.WriteFile(path, b, 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}

	got, err := loadSeedFile(path)
	if err != nil {
		t.Fatalf("loadSeedFile: %v", err)
	}
	if got.Organization == "" || got.Repo == "" {
		t.Fatalf("expected parsed organization and repo, got: %+v", got)
	}
	if got.Branch != "dev" {
		t.Fatalf("expected trimmed branch 'dev', got %q", got.Branch)
	}
}

func TestLoadSeedFile_MissingRequiredFields(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "seed.json")
	if err := os.WriteFile(path, []byte("{}"), 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}

	if _, err := loadSeedFile(path); err == nil {
		t.Fatalf("expected error for missing required fields")
	}
}

func TestEnsureGlobalSeed_EmptyPathNoop(t *testing.T) {
	if err := ensureGlobalSeed("", model.Seed{Organization: "org", Repo: "repo"}, false); err != nil {
		t.Fatalf("ensureGlobalSeed empty path: %v", err)
	}
}

func TestEnsureGlobalSeed_NewFileCreated(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "global", OlafConfigFilename)
	seed := model.Seed{Organization: "Org", Repo: "Repo", Branch: "main"}

	if err := ensureGlobalSeed(path, seed, false); err != nil {
		t.Fatalf("ensureGlobalSeed new file: %v", err)
	}

	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("ReadFile: %v", err)
	}
	var out model.Seed
	if err := json.Unmarshal(b, &out); err != nil {
		t.Fatalf("unmarshal: %v", err)
	}
	if out.Organization != "Org" || out.Repo != "Repo" || out.Branch != "main" {
		t.Fatalf("unexpected saved seed via ensureGlobalSeed: %+v", out)
	}
}

func TestEnsureGlobalSeed_ExistingNoOverwrite(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, OlafConfigFilename)
	orig := model.Seed{Organization: "OrigOrg", Repo: "OrigRepo", Branch: "orig"}
	if err := SaveSeed(path, orig); err != nil {
		t.Fatalf("SaveSeed: %v", err)
	}

	// Call ensureGlobalSeed with overwrite=false; file should remain unchanged
	if err := ensureGlobalSeed(path, model.Seed{Organization: "NewOrg", Repo: "NewRepo", Branch: "new"}, false); err != nil {
		t.Fatalf("ensureGlobalSeed existing no-overwrite: %v", err)
	}

	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("ReadFile: %v", err)
	}
	var out model.Seed
	if err := json.Unmarshal(b, &out); err != nil {
		t.Fatalf("unmarshal: %v", err)
	}
	if out.Organization != orig.Organization || out.Repo != orig.Repo || out.Branch != orig.Branch {
		t.Fatalf("seed should not be overwritten, got %+v, want %+v", out, orig)
	}
}

func TestEnsureGlobalSeed_ExistingWithOverwrite(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, OlafConfigFilename)
	orig := model.Seed{Organization: "OrigOrg", Repo: "OrigRepo", Branch: "orig"}
	if err := SaveSeed(path, orig); err != nil {
		t.Fatalf("SaveSeed: %v", err)
	}

	updated := model.Seed{Organization: "NewOrg", Repo: "NewRepo", Branch: "new"}
	if err := ensureGlobalSeed(path, updated, true); err != nil {
		t.Fatalf("ensureGlobalSeed existing overwrite: %v", err)
	}

	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("ReadFile: %v", err)
	}
	var out model.Seed
	if err := json.Unmarshal(b, &out); err != nil {
		t.Fatalf("unmarshal: %v", err)
	}
	if out.Organization != updated.Organization || out.Repo != updated.Repo || out.Branch != updated.Branch {
		t.Fatalf("seed should be overwritten, got %+v, want %+v", out, updated)
	}
}
