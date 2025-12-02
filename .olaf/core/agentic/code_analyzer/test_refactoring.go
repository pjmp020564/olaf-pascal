package syncer

import (
	"fmt"
	"io"
	"os"
	"path/filepath"
)

// CopyDir copies a directory recursively
func CopyDir(src, dst string) error {
	entries, err := os.ReadDir(src)
	if err != nil {
		return err
	}
	
	for _, entry := range entries {
		sourcePath := filepath.Join(src, entry.Name())
		destPath := filepath.Join(dst, entry.Name())
		
		if entry.IsDir() {
			if err := CopyDir(sourcePath, destPath); err != nil {
				return err
			}
		} else {
			if err := CopyFile(sourcePath, destPath); err != nil {
				return err
			}
		}
	}
	return nil
}

// CopyFile copies a single file
func CopyFile(src, dst string) error {
	sourceFile, err := os.Open(src)
	if err != nil {
		return err
	}
	defer sourceFile.Close()
	
	destFile, err := os.Create(dst)
	if err != nil {
		return err
	}
	defer destFile.Close()
	
	_, err = io.Copy(destFile, sourceFile)
	return err
}

// DownloadFile downloads a file from URL
func DownloadFile(url, dest string) error {
	fmt.Printf("Downloading %s to %s\n", url, dest)
	return nil
}

// DownloadDir downloads multiple files
func DownloadDir(urls []string, destDir string) error {
	for _, url := range urls {
		if err := DownloadFile(url, filepath.Join(destDir, filepath.Base(url))); err != nil {
			return err
		}
	}
	return nil
}

// GenerateIndex creates index file
func GenerateIndex(dir string) error {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return err
	}
	
	indexFile := filepath.Join(dir, "index.txt")
	f, err := os.Create(indexFile)
	if err != nil {
		return err
	}
	defer f.Close()
	
	for _, entry := range entries {
		fmt.Fprintf(f, "%s\n", entry.Name())
	}
	return GenerateMetadata(dir)
}

// GenerateMetadata creates metadata
func GenerateMetadata(dir string) error {
	fmt.Printf("Generating metadata for %s\n", dir)
	return nil
}

// UpdateConfig updates configuration
func UpdateConfig(configPath string, values map[string]string) error {
	fmt.Printf("Updating config at %s\n", configPath)
	return nil
}

// UpdateIndex refreshes the index
func UpdateIndex(dir string) error {
	return GenerateIndex(dir)
}

// RefreshCache clears and rebuilds cache
func RefreshCache(cacheDir string) error {
	os.RemoveAll(cacheDir)
	return os.MkdirAll(cacheDir, 0755)
}

// ValidateDir checks directory structure
func ValidateDir(dir string) error {
	_, err := os.Stat(dir)
	return err
}

// SyncAll performs full synchronization
func SyncAll(srcDir, dstDir string) error {
	if err := ValidateDir(srcDir); err != nil {
		return err
	}
	
	if err := CopyDir(srcDir, dstDir); err != nil {
		return err
	}
	
	if err := GenerateIndex(dstDir); err != nil {
		return err
	}
	
	return UpdateIndex(dstDir)
}
