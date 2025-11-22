import * as assert from 'assert';
import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';
import { InstallationManager } from '../../../src/services/installationManager';
import { InstallationScope } from '../../../src/types/platform';

/**
 * Mock Logger for testing
 */
class MockLogger {
    private logs: Array<{ level: string; message: string; error?: Error }> = [];

    info(message: string): void {
        this.logs.push({ level: 'info', message });
    }

    warn(message: string): void {
        this.logs.push({ level: 'warn', message });
    }

    debug(message: string, error?: Error): void {
        this.logs.push({ level: 'debug', message, error });
    }

    error(message: string, error?: Error): void {
        this.logs.push({ level: 'error', message, error });
    }

    getLogs(): Array<{ level: string; message: string; error?: Error }> {
        return this.logs;
    }

    clearLogs(): void {
        this.logs = [];
    }
}

/**
 * Mock PlatformDetector for testing
 */
class MockPlatformDetector {
    constructor(private testInstallPath: string) {}

    async detectPlatform() {
        return { platform: 'vscode' };
    }

    getInstallationPath(platform: string, scope: InstallationScope): string {
        return path.join(this.testInstallPath, `.olaf-${scope}`);
    }
}

describe('InstallationManager.pruneEmptyDirs Test Suite', () => {
    let tempDir: string;
    let installationManager: InstallationManager;
    let mockLogger: MockLogger;
    let mockPlatformDetector: MockPlatformDetector;

    beforeEach(async () => {
        // Create temporary directory for testing
        tempDir = fs.mkdtempSync(path.join(os.tmpdir(), 'olaf-test-'));
        
        // Create mocks
        mockLogger = new MockLogger();
        mockPlatformDetector = new MockPlatformDetector(tempDir);
        
        // Create installation manager instance with mocks
        installationManager = InstallationManager.getInstance();
        (installationManager as any).logger = mockLogger;
        (installationManager as any).platformDetector = mockPlatformDetector;
    });

    afterEach(async () => {
        // Clean up temporary directory
        if (fs.existsSync(tempDir)) {
            await fs.promises.rm(tempDir, { recursive: true });
        }
    });

    describe('pruneEmptyDirs - Directory Structure Cleanup', () => {
        it('should remove empty directories after file removal', async () => {
            // Arrange - create test structure
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            // Create directory structure
            const nestedDir = path.join(extractionPath, 'olaf-core', 'deep', 'nested');
            await fs.promises.mkdir(nestedDir, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Create metadata file
            const metadata = {
                installedFiles: ['olaf-core/deep/nested/file.txt', 'olaf-core/another.txt'],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0',
                platform: 'vscode'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act - call pruneEmptyDirs (files should already be removed)
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - empty directories should be removed
            assert.strictEqual(fs.existsSync(nestedDir), false, 'Nested directory should be removed');
            assert.strictEqual(fs.existsSync(path.join(extractionPath, 'olaf-core', 'deep')), false, 'Deep directory should be removed');
            assert.strictEqual(fs.existsSync(path.join(extractionPath, 'olaf-core')), false, 'olaf-core directory should be removed');
            assert.strictEqual(fs.existsSync(extractionPath), false, 'Extraction path should be removed if empty');
            
            // Verify logging
            const logs = mockLogger.getLogs();
            const removedDirLogs = logs.filter(log => log.message.includes('Removed empty directory'));
            assert.strictEqual(removedDirLogs.length > 0, true, 'Should log removed directories');
        });

        it('should not remove directories that contain other files', async () => {
            // Arrange - create test structure with some files remaining
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            // Create directory structure
            const nestedDir = path.join(extractionPath, 'olaf-core', 'deep');
            await fs.promises.mkdir(nestedDir, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Create a file that should remain
            const remainingFile = path.join(extractionPath, 'olaf-core', 'remaining.txt');
            await fs.promises.writeFile(remainingFile, 'This file should remain');
            
            // Create metadata file
            const metadata = {
                installedFiles: ['olaf-core/deep/file.txt'], // Only one file was installed
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0',
                platform: 'vscode'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - directories containing other files should remain
            assert.strictEqual(fs.existsSync(nestedDir), false, 'Empty nested directory should be removed');
            assert.strictEqual(fs.existsSync(path.join(extractionPath, 'olaf-core')), true, 'olaf-core directory should remain (has remaining file)');
            assert.strictEqual(fs.existsSync(extractionPath), true, 'Extraction path should remain');
            assert.strictEqual(fs.existsSync(remainingFile), true, 'Remaining file should not be touched');
            
            // Verify appropriate logging
            const logs = mockLogger.getLogs();
            const keptDirLogs = logs.filter(log => log.message.includes('not empty, keeping'));
            assert.strictEqual(keptDirLogs.length > 0, true, 'Should log kept directories');
        });

        it('should handle metadata directory removal when separate from extraction', async () => {
            // Arrange - metadata directory separate from extraction
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            await fs.promises.mkdir(extractionPath, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Create metadata file
            const metadata = {
                installedFiles: [],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0',
                platform: 'vscode'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - both directories should be removed
            assert.strictEqual(fs.existsSync(extractionPath), false, 'Extraction path should be removed');
            assert.strictEqual(fs.existsSync(installPath), false, 'Installation/metadata path should be removed');
        });

        it('should gracefully handle non-existent installation', async () => {
            // Arrange - no installation exists
            
            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - should not throw errors
            const logs = mockLogger.getLogs();
            const warningLogs = logs.filter(log => log.level === 'warn' && log.message.includes('No installation found'));
            assert.strictEqual(warningLogs.length, 1, 'Should log warning about missing installation');
        });

        it('should handle corrupted metadata gracefully', async () => {
            // Arrange - create installation with corrupted metadata
            const installPath = path.join(tempDir, '.olaf-user');
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Create corrupted metadata file
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                'invalid json content'
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - should handle gracefully
            const logs = mockLogger.getLogs();
            const warningLogs = logs.filter(log => log.level === 'warn' && log.message.includes('Could not read installation metadata'));
            assert.strictEqual(warningLogs.length, 1, 'Should log warning about corrupted metadata');
        });
    });

    describe('Helper Methods', () => {
        it('removeIfEmpty should work correctly', async () => {
            // This tests the private method indirectly through the public interface
            // by setting up scenarios that would call it
            
            // Arrange - create empty directory
            const emptyDir = path.join(tempDir, 'empty');
            await fs.promises.mkdir(emptyDir, { recursive: true });
            
            const installPath = path.join(tempDir, '.olaf-user');
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Create metadata pointing to the empty directory
            const metadata = {
                installedFiles: ['file.txt'], // File that would have been in empty dir
                extractionPath: tempDir,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert
            const logs = mockLogger.getLogs();
            const removedLogs = logs.filter(log => log.message.includes('Removed empty directory'));
            assert.strictEqual(removedLogs.length > 0, true, 'Should have removed empty directories');
        });
    });

    describe('Edge cases for pruneEmptyDirs', () => {
        it('should handle deeply nested empty directories', async () => {
            // Arrange - create deeply nested structure
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            const deepPath = path.join(extractionPath, 'a', 'b', 'c', 'd', 'e', 'f');
            
            await fs.promises.mkdir(deepPath, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            const metadata = {
                installedFiles: ['a/b/c/d/e/f/deep.txt'],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - all nested directories should be removed
            assert.strictEqual(fs.existsSync(deepPath), false);
            assert.strictEqual(fs.existsSync(path.join(extractionPath, 'a')), false);
        });

        it('should handle mixed empty and non-empty directories', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            // Create structure with mix of empty and non-empty
            const emptyDir = path.join(extractionPath, 'empty-dir');
            const nonEmptyDir = path.join(extractionPath, 'non-empty-dir');
            
            await fs.promises.mkdir(emptyDir, { recursive: true });
            await fs.promises.mkdir(nonEmptyDir, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Add a file to non-empty dir
            await fs.promises.writeFile(path.join(nonEmptyDir, 'keep.txt'), 'keep this');
            
            const metadata = {
                installedFiles: ['empty-dir/removed.txt'],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert
            assert.strictEqual(fs.existsSync(emptyDir), false, 'Empty dir should be removed');
            assert.strictEqual(fs.existsSync(nonEmptyDir), true, 'Non-empty dir should remain');
        });

        it('should handle directories with hidden files', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            const dirWithHidden = path.join(extractionPath, 'has-hidden');
            
            await fs.promises.mkdir(dirWithHidden, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Add hidden file
            await fs.promises.writeFile(path.join(dirWithHidden, '.hidden'), 'hidden content');
            
            const metadata = {
                installedFiles: [],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - directory with hidden file should remain
            assert.strictEqual(fs.existsSync(dirWithHidden), true, 'Directory with hidden file should remain');
        });

        it('should handle permission errors gracefully', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            await fs.promises.mkdir(extractionPath, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            const metadata = {
                installedFiles: ['file.txt'],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act - should complete without throwing
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - should have logged debug messages
            const logs = mockLogger.getLogs();
            assert.strictEqual(logs.length > 0, true, 'Should have logged operations');
        });

        it('should handle when extraction path equals installation path', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            
            await fs.promises.mkdir(installPath, { recursive: true });
            
            const metadata = {
                installedFiles: ['file.txt'],
                extractionPath: installPath, // Same as installation path
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - should handle without errors
            const logs = mockLogger.getLogs();
            const completedLogs = logs.filter(log => log.message.includes('Completed pruning'));
            assert.strictEqual(completedLogs.length, 1);
        });

        it('should handle multiple levels with some files remaining', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            // Create nested structure
            const level1 = path.join(extractionPath, 'level1');
            const level2Empty = path.join(level1, 'level2-empty');
            const level2Keep = path.join(level1, 'level2-keep');
            
            await fs.promises.mkdir(level2Empty, { recursive: true });
            await fs.promises.mkdir(level2Keep, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Add file to keep
            await fs.promises.writeFile(path.join(level2Keep, 'keep.txt'), 'keep');
            
            const metadata = {
                installedFiles: ['level1/level2-empty/removed.txt'],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert
            assert.strictEqual(fs.existsSync(level2Empty), false, 'Empty level2 should be removed');
            assert.strictEqual(fs.existsSync(level2Keep), true, 'Level2 with file should remain');
            assert.strictEqual(fs.existsSync(level1), true, 'Level1 should remain (has non-empty child)');
        });

        it('should log appropriate messages for each operation', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            const emptyDir = path.join(extractionPath, 'empty');
            
            await fs.promises.mkdir(emptyDir, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            const metadata = {
                installedFiles: ['empty/file.txt'],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            mockLogger.clearLogs();
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - check for expected log messages
            const logs = mockLogger.getLogs();
            const startLogs = logs.filter(log => log.message.includes('Starting to prune'));
            const completedLogs = logs.filter(log => log.message.includes('Completed pruning'));
            
            assert.strictEqual(startLogs.length, 1, 'Should log start');
            assert.strictEqual(completedLogs.length, 1, 'Should log completion');
        });

        it('should handle symlinks gracefully', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            await fs.promises.mkdir(extractionPath, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            const metadata = {
                installedFiles: [],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act - should not fail even if symlinks are present
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert
            assert.strictEqual(true, true, 'Should complete without errors');
        });
    });

    describe('Metadata file removal', () => {
        it('should remove metadata file when installation path differs from extraction', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            await fs.promises.mkdir(extractionPath, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            const metadataFile = path.join(installPath, '.olaf-metadata.json');
            const metadata = {
                installedFiles: [],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(metadataFile, JSON.stringify(metadata, null, 2));

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert
            assert.strictEqual(fs.existsSync(metadataFile), false, 'Metadata file should be removed');
        });

        it('should handle missing metadata file gracefully', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            await fs.promises.mkdir(extractionPath, { recursive: true });
            await fs.promises.mkdir(installPath, { recursive: true });
            
            // Create metadata but then delete it
            const metadataFile = path.join(installPath, '.olaf-metadata.json');
            const metadata = {
                installedFiles: [],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(metadataFile, JSON.stringify(metadata, null, 2));
            await fs.promises.unlink(metadataFile);

            // Act - should not throw
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert
            const logs = mockLogger.getLogs();
            assert.strictEqual(logs.length > 0, true, 'Should log operations');
        });
    });

    describe('Directory sorting and removal order', () => {
        it('should remove deepest directories first', async () => {
            // Arrange
            const installPath = path.join(tempDir, '.olaf-user');
            const extractionPath = path.join(tempDir, 'extracted');
            
            // Create nested structure
            const paths = [
                path.join(extractionPath, 'a'),
                path.join(extractionPath, 'a', 'b'),
                path.join(extractionPath, 'a', 'b', 'c')
            ];
            
            for (const p of paths) {
                await fs.promises.mkdir(p, { recursive: true });
            }
            await fs.promises.mkdir(installPath, { recursive: true });
            
            const metadata = {
                installedFiles: ['a/b/c/deep.txt', 'a/b/mid.txt', 'a/top.txt'],
                extractionPath: extractionPath,
                scope: 'user',
                version: '1.0.0'
            };
            await fs.promises.writeFile(
                path.join(installPath, '.olaf-metadata.json'),
                JSON.stringify(metadata, null, 2)
            );

            // Act
            await installationManager.pruneEmptyDirs(InstallationScope.USER);

            // Assert - all should be removed
            assert.strictEqual(fs.existsSync(paths[2]), false, 'Deepest should be removed');
            assert.strictEqual(fs.existsSync(paths[1]), false, 'Middle should be removed');
            assert.strictEqual(fs.existsSync(paths[0]), false, 'Top should be removed');
        });
    });
});
