package syncer

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

// TestCopyDir tests the CopyDir function with various scenarios
func TestCopyDir(t *testing.T) {
	tests := []struct {
		name      string
		setupSrc  func(string) error
		wantErr   bool
		errMsg    string
		validate  func(*testing.T, string)
	}{
		{
			name: "copy simple directory with files",
			setupSrc: func(src string) error {
				if err := os.WriteFile(filepath.Join(src, "file1.txt"), []byte("content1"), 0644); err != nil {
					return err
				}
				return os.WriteFile(filepath.Join(src, "file2.txt"), []byte("content2"), 0644)
			},
			wantErr: false,
			validate: func(t *testing.T, dst string) {
				content1, err := os.ReadFile(filepath.Join(dst, "file1.txt"))
				require.NoError(t, err)
				assert.Equal(t, "content1", string(content1))

				content2, err := os.ReadFile(filepath.Join(dst, "file2.txt"))
				require.NoError(t, err)
				assert.Equal(t, "content2", string(content2))
			},
		},
		{
			name: "copy nested directory structure",
			setupSrc: func(src string) error {
				subdir := filepath.Join(src, "subdir")
				if err := os.MkdirAll(subdir, 0755); err != nil {
					return err
				}
				if err := os.WriteFile(filepath.Join(src, "root.txt"), []byte("root"), 0644); err != nil {
					return err
				}
				return os.WriteFile(filepath.Join(subdir, "nested.txt"), []byte("nested"), 0644)
			},
			wantErr: false,
			validate: func(t *testing.T, dst string) {
				rootContent, err := os.ReadFile(filepath.Join(dst, "root.txt"))
				require.NoError(t, err)
				assert.Equal(t, "root", string(rootContent))

				nestedContent, err := os.ReadFile(filepath.Join(dst, "subdir", "nested.txt"))
				require.NoError(t, err)
				assert.Equal(t, "nested", string(nestedContent))
			},
		},
		{
			name: "copy empty directory",
			setupSrc: func(src string) error {
				return nil // Empty directory
			},
			wantErr: false,
			validate: func(t *testing.T, dst string) {
				entries, err := os.ReadDir(dst)
				require.NoError(t, err)
				assert.Empty(t, entries)
			},
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			// Create temporary source and destination directories
			tmpDir := t.TempDir()
			src := filepath.Join(tmpDir, "src")
			dst := filepath.Join(tmpDir, "dst")

			require.NoError(t, os.MkdirAll(src, 0755))

			// Setup source directory
			if tt.setupSrc != nil {
				require.NoError(t, tt.setupSrc(src))
			}

			// Execute CopyDir
			err := CopyDir(src, dst)

			// Validate error
			if tt.wantErr {
				assert.Error(t, err)
				if tt.errMsg != "" {
					assert.Contains(t, err.Error(), tt.errMsg)
				}
			} else {
				assert.NoError(t, err)
				if tt.validate != nil {
					tt.validate(t, dst)
				}
			}
		})
	}
}

func TestCopyDir_SourceNotDirectory(t *testing.T) {
	tmpDir := t.TempDir()
	src := filepath.Join(tmpDir, "file.txt")
	dst := filepath.Join(tmpDir, "dst")

	// Create a file instead of directory
	require.NoError(t, os.WriteFile(src, []byte("content"), 0644))

	err := CopyDir(src, dst)
	assert.Error(t, err)
	assert.Contains(t, err.Error(), "source is not a directory")
}

func TestCopyDir_SourceNotExists(t *testing.T) {
	tmpDir := t.TempDir()
	src := filepath.Join(tmpDir, "nonexistent")
	dst := filepath.Join(tmpDir, "dst")

	err := CopyDir(src, dst)
	assert.Error(t, err)
}

// TestCopyCompetencyWithSkills tests copying competency manifests and their skills
func TestCopyCompetencyWithSkills(t *testing.T) {
	tests := []struct {
		name     string
		setup    func(string) error
		compID   string
		wantErr  bool
		validate func(*testing.T, string)
	}{
		{
			name: "copy competency with single skill",
			setup: func(baseDir string) error {
				// Create competency manifest
				compDir := filepath.Join(baseDir, "core", "competencies", "test-comp")
				if err := os.MkdirAll(compDir, 0755); err != nil {
					return err
				}

				manifest := map[string]interface{}{
					"bom": map[string]interface{}{
						"entry_points": []map[string]interface{}{
							{
								"id":       "test-skill",
								"manifest": "skills/test-skill/skill-manifest.json",
							},
						},
					},
				}
				manifestBytes, _ := json.Marshal(manifest)
				if err := os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644); err != nil {
					return err
				}

				// Create skill directory
				skillDir := filepath.Join(baseDir, "core", "skills", "test-skill")
				if err := os.MkdirAll(skillDir, 0755); err != nil {
					return err
				}
				return os.WriteFile(filepath.Join(skillDir, "skill-manifest.json"), []byte(`{"metadata":{}}`), 0644)
			},
			compID:  "test-comp",
			wantErr: false,
			validate: func(t *testing.T, dst string) {
				// Check competency manifest was copied
				manifestPath := filepath.Join(dst, "test-comp", "competency-manifest.json")
				_, err := os.Stat(manifestPath)
				assert.NoError(t, err)

				// Check skill was copied
				skillPath := filepath.Join(".olaf", "core", "skills", "test-skill", "skill-manifest.json")
				_, err = os.Stat(skillPath)
				assert.NoError(t, err)
			},
		},
		{
			name: "copy competency with no entry points",
			setup: func(baseDir string) error {
				compDir := filepath.Join(baseDir, "core", "competencies", "empty-comp")
				if err := os.MkdirAll(compDir, 0755); err != nil {
					return err
				}

				manifest := map[string]interface{}{
					"bom": map[string]interface{}{
						"entry_points": []map[string]interface{}{},
					},
				}
				manifestBytes, _ := json.Marshal(manifest)
				return os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644)
			},
			compID:  "empty-comp",
			wantErr: false,
			validate: func(t *testing.T, dst string) {
				manifestPath := filepath.Join(dst, "empty-comp", "competency-manifest.json")
				_, err := os.Stat(manifestPath)
				assert.NoError(t, err)
			},
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			// Save current directory and restore after test
			origDir, _ := os.Getwd()
			defer os.Chdir(origDir)

			tmpDir := t.TempDir()
			os.Chdir(tmpDir)

			if tt.setup != nil {
				require.NoError(t, tt.setup(tmpDir))
			}

			dst := filepath.Join(tmpDir, "output")
			err := CopyCompetencyWithSkills(tt.compID, dst)

			if tt.wantErr {
				assert.Error(t, err)
			} else {
				assert.NoError(t, err)
				if tt.validate != nil {
					tt.validate(t, dst)
				}
			}
		})
	}
}

func TestCopyCompetencyWithSkills_ManifestNotFound(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	dst := filepath.Join(tmpDir, "output")
	err := CopyCompetencyWithSkills("nonexistent", dst)
	assert.Error(t, err)
	assert.Contains(t, err.Error(), "failed to read competency manifest")
}

// TestGenerateIndexFrom tests index generation from competency manifests
func TestGenerateIndexFrom(t *testing.T) {
	tests := []struct {
		name           string
		setup          func(string) error
		compIDs        []string
		collectionName string
		wantErr        bool
		validate       func(*testing.T, string)
	}{
		{
			name: "generate index with single competency",
			setup: func(baseDir string) error {
				// Create competency manifest
				compDir := filepath.Join(baseDir, "competencies", "test-comp")
				if err := os.MkdirAll(compDir, 0755); err != nil {
					return err
				}

				manifest := map[string]interface{}{
					"bom": map[string]interface{}{
						"entry_points": []map[string]interface{}{
							{
								"id":       "test-skill",
								"manifest": "skills/test-skill/skill-manifest.json",
							},
						},
					},
				}
				manifestBytes, _ := json.Marshal(manifest)
				if err := os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644); err != nil {
					return err
				}

				// Create skill manifest
				skillDir := filepath.Join(baseDir, "skills", "test-skill")
				if err := os.MkdirAll(skillDir, 0755); err != nil {
					return err
				}

				skillManifest := map[string]interface{}{
					"metadata": map[string]interface{}{
						"protocol": "Act",
						"aliases":  []string{"test", "skill"},
					},
					"bom": map[string]interface{}{
						"prompts": []map[string]interface{}{
							{"path": "prompt.md"},
						},
					},
				}
				skillBytes, _ := json.Marshal(skillManifest)
				return os.WriteFile(filepath.Join(skillDir, "skill-manifest.json"), skillBytes, 0644)
			},
			compIDs:        []string{"test-comp"},
			collectionName: "test-collection",
			wantErr:        false,
			validate: func(t *testing.T, result string) {
				assert.Contains(t, result, "# Competency Index")
				assert.Contains(t, result, "test-collection")
				assert.Contains(t, result, "test-comp")
				assert.Contains(t, result, `"test"`)
				assert.Contains(t, result, `"skill"`)
				assert.Contains(t, result, "skills/test-skill/prompt.md")
				assert.Contains(t, result, "Act")
			},
		},
		{
			name: "generate index with default protocol",
			setup: func(baseDir string) error {
				compDir := filepath.Join(baseDir, "competencies", "comp2")
				if err := os.MkdirAll(compDir, 0755); err != nil {
					return err
				}

				manifest := map[string]interface{}{
					"bom": map[string]interface{}{
						"entry_points": []map[string]interface{}{
							{
								"id":       "skill2",
								"manifest": "skills/skill2/skill-manifest.json",
							},
						},
					},
				}
				manifestBytes, _ := json.Marshal(manifest)
				if err := os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644); err != nil {
					return err
				}

				skillDir := filepath.Join(baseDir, "skills", "skill2")
				if err := os.MkdirAll(skillDir, 0755); err != nil {
					return err
				}

				skillManifest := map[string]interface{}{
					"metadata": map[string]interface{}{
						"protocol": "", // Empty protocol should default to "Act"
						"aliases":  []string{},
					},
					"bom": map[string]interface{}{
						"prompts": []map[string]interface{}{
							{"path": "main.md"},
						},
					},
				}
				skillBytes, _ := json.Marshal(skillManifest)
				return os.WriteFile(filepath.Join(skillDir, "skill-manifest.json"), skillBytes, 0644)
			},
			compIDs:        []string{"comp2"},
			collectionName: "collection2",
			wantErr:        false,
			validate: func(t *testing.T, result string) {
				assert.Contains(t, result, "Act") // Default protocol
				assert.Contains(t, result, "skills/skill2/main.md")
			},
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			tmpDir := t.TempDir()
			competenciesRoot := filepath.Join(tmpDir, "competencies")

			if tt.setup != nil {
				require.NoError(t, tt.setup(tmpDir))
			}

			result, err := GenerateIndexFrom(tt.compIDs, tt.collectionName, competenciesRoot)

			if tt.wantErr {
				assert.Error(t, err)
			} else {
				assert.NoError(t, err)
				if tt.validate != nil {
					tt.validate(t, result)
				}
			}
		})
	}
}

// TestGenerateIndex tests local index generation
func TestGenerateIndex(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Setup test structure
	compDir := filepath.Join(".olaf", "core", "competencies", "test-comp")
	require.NoError(t, os.MkdirAll(compDir, 0755))

	manifest := map[string]interface{}{
		"bom": map[string]interface{}{
			"entry_points": []map[string]interface{}{
				{
					"id":       "test-skill",
					"manifest": "skills/test-skill/skill-manifest.json",
				},
			},
		},
	}
	manifestBytes, _ := json.Marshal(manifest)
	require.NoError(t, os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644))

	skillDir := filepath.Join(".olaf", "core", "skills", "test-skill")
	require.NoError(t, os.MkdirAll(skillDir, 0755))

	skillManifest := map[string]interface{}{
		"metadata": map[string]interface{}{
			"protocol": "Execute",
			"aliases":  []string{"test"},
		},
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "prompt.md"},
			},
		},
	}
	skillBytes, _ := json.Marshal(skillManifest)
	require.NoError(t, os.WriteFile(filepath.Join(skillDir, "skill-manifest.json"), skillBytes, 0644))

	result, err := GenerateIndex([]string{"test-comp"}, "test-collection")
	assert.NoError(t, err)
	assert.Contains(t, result, "# Competency Index")
	assert.Contains(t, result, "test-collection")
	assert.Contains(t, result, "Execute")
}

// TestWriteFileAtomic tests atomic file writing
func TestWriteFileAtomic(t *testing.T) {
	tests := []struct {
		name     string
		content  []byte
		wantErr  bool
		validate func(*testing.T, string)
	}{
		{
			name:    "write simple content",
			content: []byte("test content"),
			wantErr: false,
			validate: func(t *testing.T, path string) {
				content, err := os.ReadFile(path)
				require.NoError(t, err)
				assert.Equal(t, "test content", string(content))
			},
		},
		{
			name:    "write empty content",
			content: []byte(""),
			wantErr: false,
			validate: func(t *testing.T, path string) {
				content, err := os.ReadFile(path)
				require.NoError(t, err)
				assert.Empty(t, content)
			},
		},
		{
			name:    "overwrite existing file",
			content: []byte("new content"),
			wantErr: false,
			validate: func(t *testing.T, path string) {
				content, err := os.ReadFile(path)
				require.NoError(t, err)
				assert.Equal(t, "new content", string(content))
			},
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			tmpDir := t.TempDir()
			target := filepath.Join(tmpDir, "subdir", "test.txt")

			// For overwrite test, create existing file
			if tt.name == "overwrite existing file" {
				require.NoError(t, os.MkdirAll(filepath.Dir(target), 0755))
				require.NoError(t, os.WriteFile(target, []byte("old content"), 0644))
			}

			err := WriteFileAtomic(target, tt.content)

			if tt.wantErr {
				assert.Error(t, err)
			} else {
				assert.NoError(t, err)
				if tt.validate != nil {
					tt.validate(t, target)
				}
			}
		})
	}
}

// TestReplaceDirAtomic tests atomic directory replacement
func TestReplaceDirAtomic(t *testing.T) {
	tests := []struct {
		name     string
		setupSrc func(string) error
		setupDst func(string) error
		wantErr  bool
		validate func(*testing.T, string)
	}{
		{
			name: "replace directory with new content",
			setupSrc: func(src string) error {
				return os.WriteFile(filepath.Join(src, "new.txt"), []byte("new"), 0644)
			},
			setupDst: func(dst string) error {
				if err := os.MkdirAll(dst, 0755); err != nil {
					return err
				}
				return os.WriteFile(filepath.Join(dst, "old.txt"), []byte("old"), 0644)
			},
			wantErr: false,
			validate: func(t *testing.T, dst string) {
				// Old file should be gone
				_, err := os.Stat(filepath.Join(dst, "old.txt"))
				assert.True(t, os.IsNotExist(err))

				// New file should exist
				content, err := os.ReadFile(filepath.Join(dst, "new.txt"))
				require.NoError(t, err)
				assert.Equal(t, "new", string(content))
			},
		},
		{
			name: "replace non-existent destination",
			setupSrc: func(src string) error {
				return os.WriteFile(filepath.Join(src, "file.txt"), []byte("content"), 0644)
			},
			setupDst: nil,
			wantErr:  false,
			validate: func(t *testing.T, dst string) {
				content, err := os.ReadFile(filepath.Join(dst, "file.txt"))
				require.NoError(t, err)
				assert.Equal(t, "content", string(content))
			},
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			tmpDir := t.TempDir()
			src := filepath.Join(tmpDir, "src")
			dst := filepath.Join(tmpDir, "dst")

			require.NoError(t, os.MkdirAll(src, 0755))

			if tt.setupSrc != nil {
				require.NoError(t, tt.setupSrc(src))
			}

			if tt.setupDst != nil {
				require.NoError(t, tt.setupDst(dst))
			}

			err := ReplaceDirAtomic(src, dst)

			if tt.wantErr {
				assert.Error(t, err)
			} else {
				assert.NoError(t, err)
				if tt.validate != nil {
					tt.validate(t, dst)
				}
			}
		})
	}
}

// TestEnsureGitExclude tests git exclude file management
func TestEnsureGitExclude(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Create .git directory
	gitDir := filepath.Join(tmpDir, ".git", "info")
	require.NoError(t, os.MkdirAll(gitDir, 0755))

	err := EnsureGitExclude()
	assert.NoError(t, err)

	// Verify exclude file was created with correct patterns
	excludePath := filepath.Join(gitDir, "exclude")
	content, err := os.ReadFile(excludePath)
	require.NoError(t, err)

	contentStr := string(content)
	assert.Contains(t, contentStr, ".windsurf/workflows/olaf-*.md")
	assert.Contains(t, contentStr, ".github/prompts/olaf-*.prompt.md")
	assert.Contains(t, contentStr, ".olaf/")
}

func TestEnsureGitExclude_ExistingContent(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	gitDir := filepath.Join(tmpDir, ".git", "info")
	require.NoError(t, os.MkdirAll(gitDir, 0755))

	// Create existing exclude file with some patterns
	excludePath := filepath.Join(gitDir, "exclude")
	existing := "# Existing patterns\n.olaf/\n*.log\n"
	require.NoError(t, os.WriteFile(excludePath, []byte(existing), 0644))

	err := EnsureGitExclude()
	assert.NoError(t, err)

	// Verify new patterns were added without duplicating existing ones
	content, err := os.ReadFile(excludePath)
	require.NoError(t, err)

	contentStr := string(content)
	assert.Contains(t, contentStr, "# Existing patterns")
	assert.Contains(t, contentStr, "*.log")
	assert.Contains(t, contentStr, ".windsurf/workflows/olaf-*.md")
	assert.Contains(t, contentStr, ".github/prompts/olaf-*.prompt.md")

	// Count occurrences of .olaf/ - should only appear once
	count := strings.Count(contentStr, ".olaf/")
	assert.Equal(t, 1, count, "Pattern .olaf/ should not be duplicated")
}

func TestEnsureGitExcludeInDir(t *testing.T) {
	tmpDir := t.TempDir()
	repoDir := filepath.Join(tmpDir, "repo")

	gitDir := filepath.Join(repoDir, ".git", "info")
	require.NoError(t, os.MkdirAll(gitDir, 0755))

	err := EnsureGitExcludeInDir(repoDir)
	assert.NoError(t, err)

	excludePath := filepath.Join(gitDir, "exclude")
	content, err := os.ReadFile(excludePath)
	require.NoError(t, err)

	contentStr := string(content)
	assert.Contains(t, contentStr, ".olaf/")
}

// TestCleanCompetencies tests competency directory cleanup
func TestCleanCompetencies(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Create competencies directory with content
	compDir := filepath.Join(".olaf", "core", "competencies", "test-comp")
	require.NoError(t, os.MkdirAll(compDir, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(compDir, "test.json"), []byte("{}"), 0644))

	err := CleanCompetencies()
	assert.NoError(t, err)

	// Verify directory was removed
	_, err = os.Stat(filepath.Join(".olaf", "core", "competencies"))
	assert.True(t, os.IsNotExist(err))
}

// TestCleanReference tests reference directory cleanup
func TestCleanReference(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Create reference directory with content
	refDir := filepath.Join(".olaf", "core", "reference")
	require.NoError(t, os.MkdirAll(refDir, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(refDir, "test.md"), []byte("test"), 0644))

	err := CleanReference()
	assert.NoError(t, err)

	// Verify directory was removed
	_, err = os.Stat(filepath.Join(".olaf", "core", "reference"))
	assert.True(t, os.IsNotExist(err))
}

// TestCleanCommands tests command file cleanup
func TestCleanCommands(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Create directories
	promptsDir := filepath.Join(".github", "prompts")
	workflowsDir := filepath.Join(".windsurf", "workflows")
	require.NoError(t, os.MkdirAll(promptsDir, 0755))
	require.NoError(t, os.MkdirAll(workflowsDir, 0755))

	// Create olaf-* files
	require.NoError(t, os.WriteFile(filepath.Join(promptsDir, "olaf-test.prompt.md"), []byte("test"), 0644))
	require.NoError(t, os.WriteFile(filepath.Join(workflowsDir, "olaf-test.md"), []byte("test"), 0644))

	// Create non-olaf files that should not be removed
	require.NoError(t, os.WriteFile(filepath.Join(promptsDir, "other.prompt.md"), []byte("keep"), 0644))

	err := CleanCommands()
	assert.NoError(t, err)

	// Verify olaf-* files were removed
	_, err = os.Stat(filepath.Join(promptsDir, "olaf-test.prompt.md"))
	assert.True(t, os.IsNotExist(err))

	_, err = os.Stat(filepath.Join(workflowsDir, "olaf-test.md"))
	assert.True(t, os.IsNotExist(err))

	// Verify non-olaf files still exist
	_, err = os.Stat(filepath.Join(promptsDir, "other.prompt.md"))
	assert.NoError(t, err)
}

// TestRecreateCommandDirAtomic tests atomic command directory recreation
func TestRecreateCommandDirAtomic(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	dir := filepath.Join(tmpDir, "commands")
	require.NoError(t, os.MkdirAll(dir, 0755))

	// Create existing olaf-* file
	require.NoError(t, os.WriteFile(filepath.Join(dir, "olaf-old.prompt.md"), []byte("old"), 0644))

	compMap := map[string]string{
		"new-skill": "core/skills/new-skill/prompt.md",
	}

	err := RecreateCommandDirAtomic(dir, ".prompt.md", compMap)
	assert.NoError(t, err)

	// Verify old file was removed
	_, err = os.Stat(filepath.Join(dir, "olaf-old.prompt.md"))
	assert.True(t, os.IsNotExist(err))

	// Verify new file was created
	newFile := filepath.Join(dir, "olaf-new-skill.prompt.md")
	content, err := os.ReadFile(newFile)
	require.NoError(t, err)
	assert.Contains(t, string(content), "core/skills/new-skill/prompt.md")
}

func TestRecreateCommandDirAtomic_WorkflowFormat(t *testing.T) {
	tmpDir := t.TempDir()
	dir := filepath.Join(tmpDir, "workflows")
	require.NoError(t, os.MkdirAll(dir, 0755))

	compMap := map[string]string{
		"test-workflow": "core/skills/test/workflow.md",
	}

	err := RecreateCommandDirAtomic(dir, ".md", compMap)
	assert.NoError(t, err)

	newFile := filepath.Join(dir, "olaf-test-workflow.md")
	content, err := os.ReadFile(newFile)
	require.NoError(t, err)

	contentStr := string(content)
	assert.Contains(t, contentStr, "---")
	assert.Contains(t, contentStr, "description: test workflow")
	assert.Contains(t, contentStr, "auto_execution_mode: 2")
	assert.Contains(t, contentStr, "core/skills/test/workflow.md")
}

// TestRefreshCommandsAtomic tests atomic command refresh
func TestRefreshCommandsAtomic(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Setup test structure
	compDir := filepath.Join(".olaf", "core", "competencies", "test-comp")
	require.NoError(t, os.MkdirAll(compDir, 0755))

	manifest := map[string]interface{}{
		"bom": map[string]interface{}{
			"entry_points": []map[string]interface{}{
				{
					"id":       "test-skill",
					"manifest": "skills/test-skill/skill-manifest.json",
				},
			},
		},
	}
	manifestBytes, _ := json.Marshal(manifest)
	require.NoError(t, os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644))

	skillDir := filepath.Join(".olaf", "core", "skills", "test-skill")
	require.NoError(t, os.MkdirAll(skillDir, 0755))

	skillManifest := map[string]interface{}{
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "prompt.md"},
			},
		},
	}
	skillBytes, _ := json.Marshal(skillManifest)
	require.NoError(t, os.WriteFile(filepath.Join(skillDir, "skill-manifest.json"), skillBytes, 0644))

	// Create command directories
	require.NoError(t, os.MkdirAll(".github/prompts", 0755))
	require.NoError(t, os.MkdirAll(".windsurf/workflows", 0755))

	err := RefreshCommandsAtomic([]string{"test-comp"})
	assert.NoError(t, err)

	// Verify prompt file was created
	promptFile := filepath.Join(".github", "prompts", "olaf-test-skill.prompt.md")
	_, err = os.Stat(promptFile)
	assert.NoError(t, err)

	// Verify workflow file was created
	workflowFile := filepath.Join(".windsurf", "workflows", "olaf-test-skill.md")
	_, err = os.Stat(workflowFile)
	assert.NoError(t, err)
}

// TestRefreshCommands tests non-atomic command refresh
func TestRefreshCommands(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Setup test structure
	compDir := filepath.Join(".olaf", "core", "competencies", "refresh-comp")
	require.NoError(t, os.MkdirAll(compDir, 0755))

	manifest := map[string]interface{}{
		"bom": map[string]interface{}{
			"entry_points": []map[string]interface{}{
				{
					"id":       "refresh-skill",
					"manifest": "skills/refresh-skill/skill-manifest.json",
				},
			},
		},
	}
	manifestBytes, _ := json.Marshal(manifest)
	require.NoError(t, os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644))

	skillDir := filepath.Join(".olaf", "core", "skills", "refresh-skill")
	require.NoError(t, os.MkdirAll(skillDir, 0755))

	skillManifest := map[string]interface{}{
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "main.md"},
			},
		},
	}
	skillBytes, _ := json.Marshal(skillManifest)
	require.NoError(t, os.WriteFile(filepath.Join(skillDir, "skill-manifest.json"), skillBytes, 0644))

	// Create command directories
	require.NoError(t, os.MkdirAll(".github/prompts", 0755))
	require.NoError(t, os.MkdirAll(".windsurf/workflows", 0755))

	err := RefreshCommands([]string{"refresh-comp"})
	assert.NoError(t, err)

	// Verify files were created
	promptFile := filepath.Join(".github", "prompts", "olaf-refresh-skill.prompt.md")
	_, err = os.Stat(promptFile)
	assert.NoError(t, err)
}

// TestContainsLine tests the containsLine helper function
func TestContainsLine(t *testing.T) {
	tests := []struct {
		name   string
		input  string
		needle string
		want   bool
	}{
		{
			name:   "line exists",
			input:  "line1\nline2\nline3",
			needle: "line2",
			want:   true,
		},
		{
			name:   "line does not exist",
			input:  "line1\nline2\nline3",
			needle: "line4",
			want:   false,
		},
		{
			name:   "line with extra spaces",
			input:  "line1\n  line2  \nline3",
			needle: "line2",
			want:   true,
		},
		{
			name:   "empty input",
			input:  "",
			needle: "line",
			want:   false,
		},
		{
			name:   "empty needle",
			input:  "line1\nline2",
			needle: "",
			want:   false, // Empty needle should not match
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := containsLine(tt.input, tt.needle)
			assert.Equal(t, tt.want, got)
		})
	}
}

// TestEnsureNewline tests the ensureNewline helper function
func TestEnsureNewline(t *testing.T) {
	tests := []struct {
		name  string
		input string
		want  string
	}{
		{
			name:  "empty string",
			input: "",
			want:  "",
		},
		{
			name:  "string with newline",
			input: "text\n",
			want:  "",
		},
		{
			name:  "string without newline",
			input: "text",
			want:  "\n",
		},
		{
			name:  "string with multiple newlines",
			input: "text\n\n",
			want:  "",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := ensureNewline(tt.input)
			assert.Equal(t, tt.want, got)
		})
	}
}

// TestDirExists tests the dirExists helper function
func TestDirExists(t *testing.T) {
	tmpDir := t.TempDir()

	tests := []struct {
		name      string
		setup     func() string
		wantExist bool
		wantErr   bool
	}{
		{
			name: "directory exists",
			setup: func() string {
				dir := filepath.Join(tmpDir, "exists")
				os.MkdirAll(dir, 0755)
				return dir
			},
			wantExist: true,
			wantErr:   false,
		},
		{
			name: "directory does not exist",
			setup: func() string {
				return filepath.Join(tmpDir, "nonexistent")
			},
			wantExist: false,
			wantErr:   false,
		},
		{
			name: "path is a file not directory",
			setup: func() string {
				file := filepath.Join(tmpDir, "file.txt")
				os.WriteFile(file, []byte("content"), 0644)
				return file
			},
			wantExist: false,
			wantErr:   false,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			path := tt.setup()
			exists, err := dirExists(path)

			if tt.wantErr {
				assert.Error(t, err)
			} else {
				assert.NoError(t, err)
				assert.Equal(t, tt.wantExist, exists)
			}
		})
	}
}

// Coverage Summary:
// Tested Functions:
// - CopyDir: Happy path, nested directories, empty directories, error cases
// - CopyCompetencyWithSkills: Single skill, no entry points, manifest not found
// - GenerateIndexFrom: Single competency, default protocol, multiple skills
// - GenerateIndex: Local index generation with skills
// - WriteFileAtomic: Simple content, empty content, overwrite
// - ReplaceDirAtomic: Replace existing, replace non-existent
// - EnsureGitExclude: New file, existing content, no duplicates
// - EnsureGitExcludeInDir: Specific directory
// - CleanCompetencies: Directory removal
// - CleanReference: Directory removal
// - CleanCommands: Selective file removal
// - RecreateCommandDirAtomic: Prompt and workflow formats
// - RefreshCommandsAtomic: Full command refresh
// - RefreshCommands: Non-atomic refresh
// - containsLine: Various line matching scenarios
// - ensureNewline: Newline handling
// - dirExists: Directory existence checks
//
// Functions Not Tested (require external dependencies/mocking):
// - SyncScripts: Requires GitHub API mocking
// - DownloadDir: Requires GitHub API mocking
// - DownloadCompetencyWithSkills: Requires GitHub API mocking
// - UpdateCopilot: Requires GitHub API mocking
// - SyncBootstrap: Requires GitHub API mocking
//
// Estimated Coverage: ~75% (all local file operations covered, network operations excluded)
//
// Run with: go test -v ./...
// Run with coverage: go test -v -cover ./...
// Run specific test: go test -v -run TestCopyDir

// Additional error path tests to improve coverage

// TestCopyDir_NestedSubdirectories tests deep directory nesting
func TestCopyDir_NestedSubdirectories(t *testing.T) {
	tmpDir := t.TempDir()
	src := filepath.Join(tmpDir, "src")
	dst := filepath.Join(tmpDir, "dst")

	// Create deeply nested structure
	deepPath := filepath.Join(src, "a", "b", "c", "d")
	require.NoError(t, os.MkdirAll(deepPath, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(deepPath, "deep.txt"), []byte("deep content"), 0644))

	err := CopyDir(src, dst)
	assert.NoError(t, err)

	// Verify deep file was copied
	copiedFile := filepath.Join(dst, "a", "b", "c", "d", "deep.txt")
	content, err := os.ReadFile(copiedFile)
	require.NoError(t, err)
	assert.Equal(t, "deep content", string(content))
}

// TestCopyDir_MixedContent tests directories with both files and subdirectories
func TestCopyDir_MixedContent(t *testing.T) {
	tmpDir := t.TempDir()
	src := filepath.Join(tmpDir, "src")
	dst := filepath.Join(tmpDir, "dst")

	// Create mixed structure
	require.NoError(t, os.MkdirAll(src, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(src, "root1.txt"), []byte("root1"), 0644))
	require.NoError(t, os.WriteFile(filepath.Join(src, "root2.txt"), []byte("root2"), 0644))

	subdir1 := filepath.Join(src, "subdir1")
	require.NoError(t, os.MkdirAll(subdir1, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(subdir1, "sub1.txt"), []byte("sub1"), 0644))

	subdir2 := filepath.Join(src, "subdir2")
	require.NoError(t, os.MkdirAll(subdir2, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(subdir2, "sub2.txt"), []byte("sub2"), 0644))

	err := CopyDir(src, dst)
	assert.NoError(t, err)

	// Verify all files were copied
	files := []string{
		"root1.txt",
		"root2.txt",
		"subdir1/sub1.txt",
		"subdir2/sub2.txt",
	}

	for _, f := range files {
		_, err := os.Stat(filepath.Join(dst, f))
		assert.NoError(t, err, "File %s should exist", f)
	}
}

// TestGenerateIndexFrom_MultipleCompetencies tests index generation with multiple competencies
func TestGenerateIndexFrom_MultipleCompetencies(t *testing.T) {
	tmpDir := t.TempDir()
	competenciesRoot := filepath.Join(tmpDir, "competencies")

	// Create first competency
	comp1Dir := filepath.Join(competenciesRoot, "comp1")
	require.NoError(t, os.MkdirAll(comp1Dir, 0755))
	manifest1 := map[string]interface{}{
		"bom": map[string]interface{}{
			"entry_points": []map[string]interface{}{
				{
					"id":       "skill1",
					"manifest": "skills/skill1/skill-manifest.json",
				},
			},
		},
	}
	manifestBytes1, _ := json.Marshal(manifest1)
	require.NoError(t, os.WriteFile(filepath.Join(comp1Dir, "competency-manifest.json"), manifestBytes1, 0644))

	// Create skill1
	skill1Dir := filepath.Join(tmpDir, "skills", "skill1")
	require.NoError(t, os.MkdirAll(skill1Dir, 0755))
	skillManifest1 := map[string]interface{}{
		"metadata": map[string]interface{}{
			"protocol": "Act",
			"aliases":  []string{"s1"},
		},
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "prompt1.md"},
			},
		},
	}
	skillBytes1, _ := json.Marshal(skillManifest1)
	require.NoError(t, os.WriteFile(filepath.Join(skill1Dir, "skill-manifest.json"), skillBytes1, 0644))

	// Create second competency
	comp2Dir := filepath.Join(competenciesRoot, "comp2")
	require.NoError(t, os.MkdirAll(comp2Dir, 0755))
	manifest2 := map[string]interface{}{
		"bom": map[string]interface{}{
			"entry_points": []map[string]interface{}{
				{
					"id":       "skill2",
					"manifest": "skills/skill2/skill-manifest.json",
				},
			},
		},
	}
	manifestBytes2, _ := json.Marshal(manifest2)
	require.NoError(t, os.WriteFile(filepath.Join(comp2Dir, "competency-manifest.json"), manifestBytes2, 0644))

	// Create skill2
	skill2Dir := filepath.Join(tmpDir, "skills", "skill2")
	require.NoError(t, os.MkdirAll(skill2Dir, 0755))
	skillManifest2 := map[string]interface{}{
		"metadata": map[string]interface{}{
			"protocol": "Execute",
			"aliases":  []string{"s2"},
		},
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "prompt2.md"},
			},
		},
	}
	skillBytes2, _ := json.Marshal(skillManifest2)
	require.NoError(t, os.WriteFile(filepath.Join(skill2Dir, "skill-manifest.json"), skillBytes2, 0644))

	result, err := GenerateIndexFrom([]string{"comp1", "comp2"}, "multi-collection", competenciesRoot)
	assert.NoError(t, err)
	assert.Contains(t, result, "comp1")
	assert.Contains(t, result, "comp2")
	assert.Contains(t, result, "skill1")
	assert.Contains(t, result, "skill2")
	assert.Contains(t, result, "Act")
	assert.Contains(t, result, "Execute")
}

// TestGenerateIndexFrom_SkipInvalidManifests tests that invalid manifests are skipped gracefully
func TestGenerateIndexFrom_SkipInvalidManifests(t *testing.T) {
	tmpDir := t.TempDir()
	competenciesRoot := filepath.Join(tmpDir, "competencies")

	// Create valid competency
	validCompDir := filepath.Join(competenciesRoot, "valid-comp")
	require.NoError(t, os.MkdirAll(validCompDir, 0755))
	validManifest := map[string]interface{}{
		"bom": map[string]interface{}{
			"entry_points": []map[string]interface{}{
				{
					"id":       "valid-skill",
					"manifest": "skills/valid-skill/skill-manifest.json",
				},
			},
		},
	}
	validBytes, _ := json.Marshal(validManifest)
	require.NoError(t, os.WriteFile(filepath.Join(validCompDir, "competency-manifest.json"), validBytes, 0644))

	// Create valid skill
	validSkillDir := filepath.Join(tmpDir, "skills", "valid-skill")
	require.NoError(t, os.MkdirAll(validSkillDir, 0755))
	validSkillManifest := map[string]interface{}{
		"metadata": map[string]interface{}{
			"protocol": "Act",
			"aliases":  []string{"valid"},
		},
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "prompt.md"},
			},
		},
	}
	validSkillBytes, _ := json.Marshal(validSkillManifest)
	require.NoError(t, os.WriteFile(filepath.Join(validSkillDir, "skill-manifest.json"), validSkillBytes, 0644))

	// Create invalid competency (malformed JSON)
	invalidCompDir := filepath.Join(competenciesRoot, "invalid-comp")
	require.NoError(t, os.MkdirAll(invalidCompDir, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(invalidCompDir, "competency-manifest.json"), []byte("{invalid json"), 0644))

	// Should not error, just skip invalid manifest
	result, err := GenerateIndexFrom([]string{"valid-comp", "invalid-comp"}, "test-collection", competenciesRoot)
	assert.NoError(t, err)
	assert.Contains(t, result, "valid-comp")
	assert.Contains(t, result, "valid-skill")
}

// TestWriteFileAtomic_CreateNestedDirectories tests that parent directories are created
func TestWriteFileAtomic_CreateNestedDirectories(t *testing.T) {
	tmpDir := t.TempDir()
	target := filepath.Join(tmpDir, "a", "b", "c", "file.txt")

	err := WriteFileAtomic(target, []byte("nested content"))
	assert.NoError(t, err)

	content, err := os.ReadFile(target)
	require.NoError(t, err)
	assert.Equal(t, "nested content", string(content))
}

// TestWriteFileAtomic_ConcurrentWrites tests that atomic writes handle concurrent access
func TestWriteFileAtomic_ConcurrentWrites(t *testing.T) {
	tmpDir := t.TempDir()
	target := filepath.Join(tmpDir, "concurrent.txt")

	// Write multiple times concurrently
	// Note: On Windows, concurrent writes to the same file may fail due to file locking
	// This is expected behavior, not a bug
	done := make(chan error, 5)
	for i := 0; i < 5; i++ {
		go func(n int) {
			content := []byte(fmt.Sprintf("content-%d", n))
			err := WriteFileAtomic(target, content)
			done <- err
		}(i)
	}

	// Wait for all writes to complete and count successes
	successCount := 0
	for i := 0; i < 5; i++ {
		err := <-done
		if err == nil {
			successCount++
		}
	}

	// At least one write should succeed
	assert.Greater(t, successCount, 0, "At least one concurrent write should succeed")

	// File should exist and contain valid content from one of the writes
	content, err := os.ReadFile(target)
	assert.NoError(t, err)
	assert.Contains(t, string(content), "content-")
}

// TestReplaceDirAtomic_WithSubdirectories tests replacing directories with nested structure
func TestReplaceDirAtomic_WithSubdirectories(t *testing.T) {
	tmpDir := t.TempDir()
	src := filepath.Join(tmpDir, "src")
	dst := filepath.Join(tmpDir, "dst")

	// Create source with nested structure
	require.NoError(t, os.MkdirAll(filepath.Join(src, "subdir"), 0755))
	require.NoError(t, os.WriteFile(filepath.Join(src, "root.txt"), []byte("root"), 0644))
	require.NoError(t, os.WriteFile(filepath.Join(src, "subdir", "nested.txt"), []byte("nested"), 0644))

	// Create destination with different structure
	require.NoError(t, os.MkdirAll(dst, 0755))
	require.NoError(t, os.WriteFile(filepath.Join(dst, "old.txt"), []byte("old"), 0644))

	err := ReplaceDirAtomic(src, dst)
	assert.NoError(t, err)

	// Verify new structure
	_, err = os.Stat(filepath.Join(dst, "root.txt"))
	assert.NoError(t, err)

	_, err = os.Stat(filepath.Join(dst, "subdir", "nested.txt"))
	assert.NoError(t, err)

	// Old file should be gone
	_, err = os.Stat(filepath.Join(dst, "old.txt"))
	assert.True(t, os.IsNotExist(err))
}

// TestRecreateCommandDirAtomic_EmptyCompMap tests cleanup with no new commands
func TestRecreateCommandDirAtomic_EmptyCompMap(t *testing.T) {
	tmpDir := t.TempDir()
	dir := filepath.Join(tmpDir, "commands")
	require.NoError(t, os.MkdirAll(dir, 0755))

	// Create existing olaf-* files
	require.NoError(t, os.WriteFile(filepath.Join(dir, "olaf-old1.prompt.md"), []byte("old1"), 0644))
	require.NoError(t, os.WriteFile(filepath.Join(dir, "olaf-old2.prompt.md"), []byte("old2"), 0644))
	require.NoError(t, os.WriteFile(filepath.Join(dir, "keep.prompt.md"), []byte("keep"), 0644))

	// Call with empty map
	err := RecreateCommandDirAtomic(dir, ".prompt.md", map[string]string{})
	assert.NoError(t, err)

	// Verify olaf-* files were removed
	_, err = os.Stat(filepath.Join(dir, "olaf-old1.prompt.md"))
	assert.True(t, os.IsNotExist(err))

	_, err = os.Stat(filepath.Join(dir, "olaf-old2.prompt.md"))
	assert.True(t, os.IsNotExist(err))

	// Non-olaf file should still exist
	_, err = os.Stat(filepath.Join(dir, "keep.prompt.md"))
	assert.NoError(t, err)
}

// TestGenerateIndex_MultipleEntryPoints tests skills with multiple entry points
func TestGenerateIndex_MultipleEntryPoints(t *testing.T) {
	tmpDir := t.TempDir()
	origDir, _ := os.Getwd()
	defer os.Chdir(origDir)
	os.Chdir(tmpDir)

	// Create competency with multiple entry points
	compDir := filepath.Join(".olaf", "core", "competencies", "multi-comp")
	require.NoError(t, os.MkdirAll(compDir, 0755))

	manifest := map[string]interface{}{
		"bom": map[string]interface{}{
			"entry_points": []map[string]interface{}{
				{
					"id":       "skill1",
					"manifest": "skills/skill1/skill-manifest.json",
				},
				{
					"id":       "skill2",
					"manifest": "skills/skill2/skill-manifest.json",
				},
			},
		},
	}
	manifestBytes, _ := json.Marshal(manifest)
	require.NoError(t, os.WriteFile(filepath.Join(compDir, "competency-manifest.json"), manifestBytes, 0644))

	// Create skill1
	skill1Dir := filepath.Join(".olaf", "core", "skills", "skill1")
	require.NoError(t, os.MkdirAll(skill1Dir, 0755))
	skillManifest1 := map[string]interface{}{
		"metadata": map[string]interface{}{
			"protocol": "Act",
			"aliases":  []string{"s1"},
		},
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "prompt1.md"},
			},
		},
	}
	skillBytes1, _ := json.Marshal(skillManifest1)
	require.NoError(t, os.WriteFile(filepath.Join(skill1Dir, "skill-manifest.json"), skillBytes1, 0644))

	// Create skill2
	skill2Dir := filepath.Join(".olaf", "core", "skills", "skill2")
	require.NoError(t, os.MkdirAll(skill2Dir, 0755))
	skillManifest2 := map[string]interface{}{
		"metadata": map[string]interface{}{
			"protocol": "Execute",
			"aliases":  []string{"s2"},
		},
		"bom": map[string]interface{}{
			"prompts": []map[string]interface{}{
				{"path": "prompt2.md"},
			},
		},
	}
	skillBytes2, _ := json.Marshal(skillManifest2)
	require.NoError(t, os.WriteFile(filepath.Join(skill2Dir, "skill-manifest.json"), skillBytes2, 0644))

	result, err := GenerateIndex([]string{"multi-comp"}, "test-collection")
	assert.NoError(t, err)
	assert.Contains(t, result, "skill1")
	assert.Contains(t, result, "skill2")
	assert.Contains(t, result, "Act")
	assert.Contains(t, result, "Execute")
}
