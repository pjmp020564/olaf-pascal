package ui

import (
	"sort"
	"testing"
)

// TestCollection_Struct tests the Collection struct
func TestCollection_Struct(t *testing.T) {
	t.Run("create collection with all fields", func(t *testing.T) {
		c := Collection{
			ID:     "test-id",
			Name:   "Test Collection",
			Source: "owner/repo@branch",
		}

		if c.ID != "test-id" {
			t.Errorf("ID = %s, want test-id", c.ID)
		}
		if c.Name != "Test Collection" {
			t.Errorf("Name = %s, want Test Collection", c.Name)
		}
		if c.Source != "owner/repo@branch" {
			t.Errorf("Source = %s, want owner/repo@branch", c.Source)
		}
	})

	t.Run("create collection without source", func(t *testing.T) {
		c := Collection{
			ID:   "minimal",
			Name: "Minimal Collection",
		}

		if c.Source != "" {
			t.Errorf("Source = %s, want empty string", c.Source)
		}
	})
}

// TestSplitCSV tests the CSV splitting utility function
func TestSplitCSV(t *testing.T) {
	tests := []struct {
		name  string
		input string
		want  []string
	}{
		{
			name:  "simple comma separated values",
			input: "a,b,c",
			want:  []string{"a", "b", "c"},
		},
		{
			name:  "values with spaces",
			input: "a, b, c",
			want:  []string{"a", "b", "c"},
		},
		{
			name:  "values with extra spaces",
			input: " a , b , c ",
			want:  []string{"a", "b", "c"},
		},
		{
			name:  "single value",
			input: "single",
			want:  []string{"single"},
		},
		{
			name:  "empty string",
			input: "",
			want:  []string{},
		},
		{
			name:  "only commas",
			input: ",,,",
			want:  []string{},
		},
		{
			name:  "commas with spaces",
			input: " , , , ",
			want:  []string{},
		},
		{
			name:  "mixed empty and non-empty",
			input: "a,,b,,c",
			want:  []string{"a", "b", "c"},
		},
		{
			name:  "trailing comma",
			input: "a,b,c,",
			want:  []string{"a", "b", "c"},
		},
		{
			name:  "leading comma",
			input: ",a,b,c",
			want:  []string{"a", "b", "c"},
		},
		{
			name:  "numbers",
			input: "1,2,3",
			want:  []string{"1", "2", "3"},
		},
		{
			name:  "mixed alphanumeric",
			input: "core,1,developer,2",
			want:  []string{"core", "1", "developer", "2"},
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := SplitCSV(tt.input)

			if len(got) != len(tt.want) {
				t.Errorf("SplitCSV(%q) length = %d, want %d", tt.input, len(got), len(tt.want))
				return
			}

			for i := range got {
				if got[i] != tt.want[i] {
					t.Errorf("SplitCSV(%q)[%d] = %s, want %s", tt.input, i, got[i], tt.want[i])
				}
			}
		})
	}
}

// TestIsDigits tests the digit checking utility function
func TestIsDigits(t *testing.T) {
	tests := []struct {
		name  string
		input string
		want  bool
	}{
		{name: "single digit", input: "5", want: true},
		{name: "multiple digits", input: "123", want: true},
		{name: "zero", input: "0", want: true},
		{name: "large number", input: "999999", want: true},
		{name: "empty string", input: "", want: false},
		{name: "alphabetic", input: "abc", want: false},
		{name: "alphanumeric", input: "a1b2", want: false},
		{name: "digits with space", input: "12 34", want: false},
		{name: "negative number", input: "-5", want: false},
		{name: "decimal number", input: "3.14", want: false},
		{name: "special characters", input: "!@#", want: false},
		{name: "mixed start with digit", input: "123abc", want: false},
		{name: "mixed end with digit", input: "abc123", want: false},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := isDigits(tt.input)
			if got != tt.want {
				t.Errorf("isDigits(%q) = %v, want %v", tt.input, got, tt.want)
			}
		})
	}
}

// TestAtoi tests the string to integer conversion utility
func TestAtoi(t *testing.T) {
	tests := []struct {
		name  string
		input string
		want  int
	}{
		{name: "zero", input: "0", want: 0},
		{name: "single digit", input: "5", want: 5},
		{name: "two digits", input: "42", want: 42},
		{name: "three digits", input: "123", want: 123},
		{name: "large number", input: "999999", want: 999999},
		{name: "leading zeros", input: "007", want: 7},
		{name: "multiple leading zeros", input: "00042", want: 42},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := atoi(tt.input)
			if got != tt.want {
				t.Errorf("atoi(%q) = %d, want %d", tt.input, got, tt.want)
			}
		})
	}
}

// TestPromptSelect_Sorting tests the sorting logic for collections
func TestPromptSelect_Sorting(t *testing.T) {
	t.Run("global collection comes first", func(t *testing.T) {
		collections := map[string]Collection{
			"developer": {ID: "developer", Name: "Developer", Source: "repo1"},
			"global":    {ID: "global", Name: "Global", Source: "repo1"},
			"core":      {ID: "core", Name: "Core", Source: "repo1"},
		}

		// Extract and sort IDs using the same logic as PromptSelect
		ids := make([]string, 0, len(collections))
		for id := range collections {
			ids = append(ids, id)
		}

		sort.Slice(ids, func(i, j int) bool {
			if ids[i] == "global" {
				return true
			}
			if ids[j] == "global" {
				return false
			}
			return ids[i] < ids[j]
		})

		if ids[0] != "global" {
			t.Errorf("first ID = %s, want global", ids[0])
		}
		if ids[1] != "core" {
			t.Errorf("second ID = %s, want core", ids[1])
		}
		if ids[2] != "developer" {
			t.Errorf("third ID = %s, want developer", ids[2])
		}
	})

	t.Run("alphabetical sort without global", func(t *testing.T) {
		collections := map[string]Collection{
			"zebra": {ID: "zebra", Name: "Zebra", Source: "repo1"},
			"alpha": {ID: "alpha", Name: "Alpha", Source: "repo1"},
			"mike":  {ID: "mike", Name: "Mike", Source: "repo1"},
		}

		ids := make([]string, 0, len(collections))
		for id := range collections {
			ids = append(ids, id)
		}

		sort.Slice(ids, func(i, j int) bool {
			if ids[i] == "global" {
				return true
			}
			if ids[j] == "global" {
				return false
			}
			return ids[i] < ids[j]
		})

		if ids[0] != "alpha" {
			t.Errorf("first ID = %s, want alpha", ids[0])
		}
		if ids[1] != "mike" {
			t.Errorf("second ID = %s, want mike", ids[1])
		}
		if ids[2] != "zebra" {
			t.Errorf("third ID = %s, want zebra", ids[2])
		}
	})

	t.Run("single global collection", func(t *testing.T) {
		collections := map[string]Collection{
			"global": {ID: "global", Name: "Global Only", Source: "repo1"},
		}

		ids := make([]string, 0, len(collections))
		for id := range collections {
			ids = append(ids, id)
		}

		if len(ids) != 1 {
			t.Errorf("expected 1 collection, got %d", len(ids))
		}
		if ids[0] != "global" {
			t.Errorf("ID = %s, want global", ids[0])
		}
	})

	t.Run("empty collections", func(t *testing.T) {
		collections := map[string]Collection{}

		ids := make([]string, 0, len(collections))
		for id := range collections {
			ids = append(ids, id)
		}

		if len(ids) != 0 {
			t.Errorf("expected 0 collections, got %d", len(ids))
		}
	})
}

// TestPromptSelect_IndexMapping tests the display number logic
func TestPromptSelect_IndexMapping(t *testing.T) {
	t.Run("global gets index 0, others sequential", func(t *testing.T) {
		// This tests the logic that would be used in PromptSelect
		// global should display as [0], core as [1], developer as [2]
		ids := []string{"global", "core", "developer"}

		expectedDisplayNums := map[string]int{
			"global":    0,
			"core":      1,
			"developer": 2,
		}

		for i, id := range ids {
			displayNum := i + 1
			if id == "global" {
				displayNum = 0
			} else if ids[0] == "global" {
				displayNum = i
			}

			expected := expectedDisplayNums[id]
			if displayNum != expected {
				t.Errorf("display number for %s = %d, want %d", id, displayNum, expected)
			}
		}
	})

	t.Run("no global, sequential from 1", func(t *testing.T) {
		ids := []string{"alpha", "beta", "gamma"}

		for i, id := range ids {
			displayNum := i + 1
			if id == "global" {
				displayNum = 0
			} else if len(ids) > 0 && ids[0] == "global" {
				displayNum = i
			}

			expectedNum := i + 1
			if displayNum != expectedNum {
				t.Errorf("display number for %s = %d, want %d", id, displayNum, expectedNum)
			}
		}
	})
}

// TestPromptSelect_CollectionDisplay tests source display logic
func TestPromptSelect_CollectionDisplay(t *testing.T) {
	t.Run("collection with source", func(t *testing.T) {
		c := Collection{
			ID:     "test",
			Name:   "Test Collection",
			Source: "owner/repo@main",
		}

		if c.Source == "" {
			t.Error("expected source to be non-empty")
		}

		// Verify source format is correct
		if c.Source != "owner/repo@main" {
			t.Errorf("Source = %s, want owner/repo@main", c.Source)
		}
	})

	t.Run("collection without source", func(t *testing.T) {
		c := Collection{
			ID:   "local",
			Name: "Local Collection",
		}

		if c.Source != "" {
			t.Errorf("expected empty source, got %s", c.Source)
		}
	})
}

// Benchmark tests for performance-critical functions
func BenchmarkSplitCSV(b *testing.B) {
	input := "core,developer,testing,documentation,advanced,1,2,3,4,5"
	for i := 0; i < b.N; i++ {
		SplitCSV(input)
	}
}

func BenchmarkIsDigits(b *testing.B) {
	for i := 0; i < b.N; i++ {
		isDigits("12345")
	}
}

func BenchmarkAtoi(b *testing.B) {
	for i := 0; i < b.N; i++ {
		atoi("12345")
	}
}

func BenchmarkSortingLogic(b *testing.B) {
	collections := map[string]Collection{
		"global":    {ID: "global", Name: "Global", Source: "repo1"},
		"core":      {ID: "core", Name: "Core", Source: "repo1"},
		"developer": {ID: "developer", Name: "Developer", Source: "repo2"},
		"testing":   {ID: "testing", Name: "Testing", Source: "repo2"},
		"docs":      {ID: "docs", Name: "Documentation", Source: "repo3"},
	}

	for i := 0; i < b.N; i++ {
		ids := make([]string, 0, len(collections))
		for id := range collections {
			ids = append(ids, id)
		}

		sort.Slice(ids, func(i, j int) bool {
			if ids[i] == "global" {
				return true
			}
			if ids[j] == "global" {
				return false
			}
			return ids[i] < ids[j]
		})
	}
}
