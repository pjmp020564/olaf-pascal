package model

import (
	"encoding/json"
	"testing"
)

func TestRegistryJSONTags(t *testing.T) {
	r := Registry{
		SecondaryRepos: []string{"https://github.com/org/primary"},
		UseOSS:         true,
	}

	b, err := json.Marshal(r)
	if err != nil {
		t.Fatalf("Marshal Registry: %v", err)
	}

	var m map[string]any
	if err := json.Unmarshal(b, &m); err != nil {
		t.Fatalf("Unmarshal Registry JSON to map: %v", err)
	}

	if _, ok := m["secondary-repos"]; !ok {
		t.Fatalf("expected key secondary-repos in JSON: %v", m)
	}
	if _, ok := m["use-oss"]; !ok {
		t.Fatalf("expected key use-oss in JSON: %v", m)
	}
}

func TestSeedJSONOmitEmpty(t *testing.T) {
	// Branch and Experimental are omitempty, so they should disappear when zero-value
	s := Seed{
		Organization: "org",
		Repo:         "repo",
	}

	b, err := json.Marshal(s)
	if err != nil {
		t.Fatalf("Marshal Seed: %v", err)
	}

	var m map[string]any
	if err := json.Unmarshal(b, &m); err != nil {
		t.Fatalf("Unmarshal Seed JSON to map: %v", err)
	}

	if _, ok := m["branch"]; ok {
		t.Fatalf("did not expect branch key in zero-value Seed JSON: %v", m)
	}
	if _, ok := m["experimental"]; ok {
		t.Fatalf("did not expect experimental key in zero-value Seed JSON: %v", m)
	}

	// Non-zero values should appear
	s.Branch = "main"
	s.Experimental = true

	b, err = json.Marshal(s)
	if err != nil {
		t.Fatalf("Marshal Seed with values: %v", err)
	}
	m = map[string]any{}
	if err := json.Unmarshal(b, &m); err != nil {
		t.Fatalf("Unmarshal Seed-with-values JSON: %v", err)
	}

	if _, ok := m["branch"]; !ok {
		t.Fatalf("expected branch key when non-empty: %v", m)
	}
	if _, ok := m["experimental"]; !ok {
		t.Fatalf("expected experimental key when true: %v", m)
	}
}

func TestCollectionsFileRoundTrip(t *testing.T) {
	orig := CollectionsFile{
		Collections: []Collection{
			{
				ID:          "core",
				Name:        "Core Collections",
				Description: "Core OLAF seeds",
				Competencies: []string{
					"skills/augment-code-unit-test",
				},
			},
		},
	}

	b, err := json.Marshal(orig)
	if err != nil {
		t.Fatalf("Marshal CollectionsFile: %v", err)
	}

	var decoded CollectionsFile
	if err := json.Unmarshal(b, &decoded); err != nil {
		t.Fatalf("Unmarshal CollectionsFile: %v", err)
	}

	if len(decoded.Collections) != 1 {
		t.Fatalf("Collections length = %d, want 1", len(decoded.Collections))
	}
	got := decoded.Collections[0]
	if got.ID != orig.Collections[0].ID || got.Name != orig.Collections[0].Name {
		t.Fatalf("decoded collection mismatch: %+v vs %+v", got, orig.Collections[0])
	}
	if len(got.Competencies) != len(orig.Collections[0].Competencies) {
		t.Fatalf("decoded competencies length = %d, want %d", len(got.Competencies), len(orig.Collections[0].Competencies))
	}
}
