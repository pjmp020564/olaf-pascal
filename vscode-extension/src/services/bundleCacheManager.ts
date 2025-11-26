import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';
import * as vscode from 'vscode';
import { promisify } from 'util';
import { GitHubService } from './githubService';
import { BundleManifest, BundleManifestEntry } from '../types/github';
import { Logger } from '../utils/logger';

const readFile = promisify(fs.readFile);
const writeFile = promisify(fs.writeFile);
const access = promisify(fs.access);
const unlink = promisify(fs.unlink);
const readdir = promisify(fs.readdir);
const mkdir = promisify(fs.mkdir);

/**
 * Repository reference for multi-repo support
 */
export interface RepoRef {
    owner: string;
    repo: string;
    branch: string;
}

/**
 * Manages bundle caching with manifest-based SHA256 verification
 * Implements the same logic as the OLAF CLI for intelligent caching
 */
export class BundleCacheManager {
    private static instance: BundleCacheManager;
    private readonly logger: Logger;
    private readonly globalCacheDir: string;
    private readonly manifestCacheFile: string;

    private constructor() {
        this.logger = Logger.getInstance();
        this.globalCacheDir = path.join(os.homedir(), '.olaf-global');
        this.manifestCacheFile = path.join(this.globalCacheDir, 'bundle-manifest-cache.json');
    }

    public static getInstance(): BundleCacheManager {
        if (!BundleCacheManager.instance) {
            BundleCacheManager.instance = new BundleCacheManager();
        }
        return BundleCacheManager.instance;
    }

    /**
     * Determine bundle type based on repository and user settings
     * Logic:
     * - If olaf.experimental = true: use 'experimental' bundle
     * - If enterprise repo (not AmadeusITGroup/Amadeus-xDLC): use 'enterprise-stable'
     * - If OSS repo (AmadeusITGroup or Amadeus-xDLC): use 'oss-stable'
     */
    private determineBundleType(owner: string, repo: string): string {
        const config = vscode.workspace.getConfiguration('olaf');
        const experimental = config.get<boolean>('experimental') || false;
        
        if (experimental) {
            return 'experimental';
        }
        
        // Check if OSS repository
        const isOSSRepo = owner === 'AmadeusITGroup' || owner === 'Amadeus-xDLC';
        
        if (isOSSRepo) {
            return 'oss-stable';
        } else {
            return 'enterprise-stable';
        }
    }

    /**
     * Get or download bundles using manifest-based caching
     * Implements the exact logic from OLAF CLI's downloadBundlesUsingManifest
     */
    public async downloadBundlesUsingManifest(
        repos: RepoRef[],
        githubService: GitHubService,
        onProgress?: (progress: number, message: string) => void
    ): Promise<Buffer[]> {
        await this.ensureCacheDir();

        // Load cached manifests
        const cachedManifests = await this.loadCachedManifests();
        const newManifests: BundleManifest[] = [];
        const bundleBuffers: Buffer[] = [];

        let totalProgress = 0;
        const progressPerRepo = 100 / repos.length;

        for (let idx = 0; idx < repos.length; idx++) {
            const repo = repos[idx];
            const repoProgress = idx * progressPerRepo;
            
            onProgress?.(repoProgress, `Processing repository ${idx + 1}/${repos.length}: ${repo.owner}/${repo.repo}`);
            
            this.logger.debug(`Downloading manifest from ${repo.owner}/${repo.repo}@${repo.branch}`);

            // Download distribution manifest from registry
            const manifest = await githubService.downloadBundleManifest(repo.branch);

            // Derive cache names based on repo info (with sanitized branch name)
            const safeBranch = repo.branch.replace(/\//g, '-');
            const ext = process.platform === 'win32' ? 'zip' : 'tar.gz';
            const cacheName = `bundle-${repo.owner}__${repo.repo}__${safeBranch}-${idx + 1}.${ext}`;
            const cachePath = path.join(this.globalCacheDir, cacheName);

            if (!manifest) {
                // Manifest missing - fall back to direct bundle download without SHA256 verification
                this.logger.warn(`Manifest miss ${repo.owner}/${repo.repo}@${repo.branch}, trying direct bundle download`);
                
                try {
                    const bundleType = this.determineBundleType(repo.owner, repo.repo);
                    const targetName = `olaf-${bundleType}.${ext}`;
                    const bundlePath = `.olaf/bundles/${targetName}`;
                    
                    onProgress?.(repoProgress + progressPerRepo * 0.3, `Downloading bundle directly from ${repo.owner}/${repo.repo}`);
                    
                    const bundleData = await githubService.downloadBundleByPath(bundlePath, repo.branch, (downloadProgress) => {
                        onProgress?.(repoProgress + progressPerRepo * 0.3 + (downloadProgress / 100) * progressPerRepo * 0.6, 
                            `Downloading: ${downloadProgress.toFixed(0)}%`);
                    });
                    
                    // Save to cache without SHA256 verification
                    await this.saveBundleToCache(cachePath, bundleData);
                    this.logger.info(`Downloaded and cached ${cacheName} (${bundleData.length} bytes, no manifest)`);
                    
                    bundleBuffers.push(bundleData);
                } catch (error) {
                    this.logger.error(`Direct download failed ${repo.owner}/${repo.repo}@${repo.branch}`, error as Error);
                }
                continue;
            }

            newManifests.push(manifest);

            // Find the bundle for our extension
            const bundleType = this.determineBundleType(repo.owner, repo.repo);
            const targetName = `olaf-${bundleType}.${ext}`;
            const bundleInfo = manifest.bundles.find(b => b.name === targetName);

            if (!bundleInfo) {
                this.logger.warn(`No ${ext} bundle in manifest ${repo.owner}/${repo.repo}@${repo.branch}`);
                continue;
            }

            // Check if we need to download or can use cache
            let needsDownload = true;
            if (idx < cachedManifests.length) {
                // Compare with cached manifest
                const cachedBundle = cachedManifests[idx].bundles.find(b => b.name === targetName);
                if (cachedBundle && cachedBundle.sha256 === bundleInfo.sha256) {
                    // SHA256 matches, check if file exists
                    try {
                        await access(cachePath);
                        const stats = await fs.promises.stat(cachePath);
                        if (stats.size > 0) {
                            needsDownload = false;
                            this.logger.debug(`Using cached ${cacheName} (SHA256 match)`);
                            
                            onProgress?.(repoProgress + progressPerRepo * 0.9, `Using cached bundle (SHA256 verified)`);
                            
                            // Load from cache
                            const cachedData = await readFile(cachePath);
                            bundleBuffers.push(cachedData);
                        }
                    } catch {
                        // File doesn't exist, need to download
                    }
                }
            }

            if (needsDownload) {
                // Download the bundle
                const bundlePath = `.olaf/bundles/${bundleInfo.name}`;
                this.logger.info(`Downloading ${repo.owner}/${repo.repo}@${repo.branch} path=${bundlePath}`);
                
                onProgress?.(repoProgress + progressPerRepo * 0.3, `Downloading bundle from ${repo.owner}/${repo.repo}`);
                
                try {
                    const bundleData = await githubService.downloadBundleByPath(bundlePath, repo.branch, (downloadProgress) => {
                        onProgress?.(repoProgress + progressPerRepo * 0.3 + (downloadProgress / 100) * progressPerRepo * 0.6, 
                            `Downloading: ${downloadProgress.toFixed(0)}%`);
                    });
                    
                    // Verify SHA256
                    const downloadedSHA = githubService.calculateSHA256(bundleData);
                    if (downloadedSHA !== bundleInfo.sha256) {
                        this.logger.error(`SHA256 mismatch ${bundlePath} (expected ${bundleInfo.sha256}, got ${downloadedSHA})`);
                        continue;
                    }
                    
                    // Save to cache
                    await this.saveBundleToCache(cachePath, bundleData);
                    this.logger.info(`Downloaded and cached ${cacheName} (${bundleData.length} bytes)`);
                    
                    onProgress?.(repoProgress + progressPerRepo * 0.95, `Downloaded and verified bundle`);
                    
                    bundleBuffers.push(bundleData);
                } catch (error) {
                    this.logger.error(`Download failed ${repo.owner}/${repo.repo}@${repo.branch}`, error as Error);
                }
            }
        }

        // Save updated manifest cache
        if (newManifests.length > 0) {
            await this.saveCachedManifests(newManifests);
        }

        // Clean up bundles with higher indices than what we have
        await this.cleanupHigherIndexBundles(repos.length);

        onProgress?.(100, 'Bundle caching completed');

        return bundleBuffers;
    }

    /**
     * Load cached bundle manifests
     */
    private async loadCachedManifests(): Promise<BundleManifest[]> {
        try {
            await access(this.manifestCacheFile);
            const data = await readFile(this.manifestCacheFile, 'utf8');
            return JSON.parse(data);
        } catch {
            return [];
        }
    }

    /**
     * Save bundle manifests to cache
     */
    private async saveCachedManifests(manifests: BundleManifest[]): Promise<void> {
        try {
            const data = JSON.stringify(manifests, null, 2);
            await writeFile(this.manifestCacheFile, data, 'utf8');
            this.logger.debug('Saved bundle manifest cache');
        } catch (error) {
            this.logger.error('Failed to save bundle manifest cache', error as Error);
        }
    }

    /**
     * Save bundle data to cache file atomically
     */
    private async saveBundleToCache(cachePath: string, data: Buffer): Promise<void> {
        const tmpPath = cachePath + '.tmp';
        try {
            await writeFile(tmpPath, data);
            await fs.promises.rename(tmpPath, cachePath);
        } catch (error) {
            // Clean up temp file on error
            try {
                await unlink(tmpPath);
            } catch {
                // Ignore cleanup errors
            }
            throw error;
        }
    }

    /**
     * Clean up obsolete bundle files with higher indices
     * Implements the exact logic from OLAF CLI's cleanupHigherIndexBundles
     */
    private async cleanupHigherIndexBundles(maxIndex: number): Promise<void> {
        try {
            const entries = await readdir(this.globalCacheDir);
            const ext = process.platform === 'win32' ? 'zip' : 'tar.gz';

            for (const entry of entries) {
                // Match pattern: bundle-*-{index}.{ext}
                if (entry.startsWith('bundle-') && entry.endsWith(`.${ext}`)) {
                    // Extract index
                    const parts = entry.split('-');
                    if (parts.length >= 4) {
                        const lastPart = parts[parts.length - 1]; // "{index}.{ext}"
                        const indexPart = lastPart.replace(`.${ext}`, '');
                        const index = parseInt(indexPart, 10);
                        
                        if (!isNaN(index) && index > maxIndex) {
                            const fullPath = path.join(this.globalCacheDir, entry);
                            try {
                                await unlink(fullPath);
                                this.logger.debug(`Cleaned up obsolete ${entry} (index ${index} > ${maxIndex})`);
                            } catch (error) {
                                this.logger.warn(`Failed to cleanup ${entry}`, error as Error);
                            }
                        }
                    }
                }
            }
        } catch (error) {
            this.logger.warn('Failed to cleanup old bundles', error as Error);
        }
    }

    /**
     * Ensure cache directory exists
     */
    private async ensureCacheDir(): Promise<void> {
        try {
            await access(this.globalCacheDir);
        } catch {
            await mkdir(this.globalCacheDir, { recursive: true });
            this.logger.debug(`Created cache directory: ${this.globalCacheDir}`);
        }
    }

    /**
     * Clear all cached bundles
     */
    public async clearCache(): Promise<void> {
        try {
            const entries = await readdir(this.globalCacheDir);
            
            for (const entry of entries) {
                if (entry.startsWith('bundle-')) {
                    const fullPath = path.join(this.globalCacheDir, entry);
                    await unlink(fullPath);
                    this.logger.debug(`Removed cached bundle: ${entry}`);
                }
            }
            
            // Remove manifest cache
            try {
                await unlink(this.manifestCacheFile);
            } catch {
                // Ignore if doesn't exist
            }
            
            this.logger.info('Cache cleared successfully');
        } catch (error) {
            this.logger.error('Failed to clear cache', error as Error);
            throw error;
        }
    }

    /**
     * Get cache statistics
     */
    public async getCacheStats(): Promise<{ totalSize: number; bundleCount: number }> {
        let totalSize = 0;
        let bundleCount = 0;

        try {
            const entries = await readdir(this.globalCacheDir);
            
            for (const entry of entries) {
                if (entry.startsWith('bundle-')) {
                    const fullPath = path.join(this.globalCacheDir, entry);
                    const stats = await fs.promises.stat(fullPath);
                    totalSize += stats.size;
                    bundleCount++;
                }
            }
        } catch (error) {
            this.logger.warn('Failed to get cache stats', error as Error);
        }

        return { totalSize, bundleCount };
    }
}
