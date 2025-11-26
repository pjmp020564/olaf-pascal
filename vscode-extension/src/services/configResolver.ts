import * as vscode from 'vscode';
import * as fs from 'fs';
import * as path from 'path';
import * as os from 'os';
import { exec } from 'child_process';
import { promisify } from 'util';
import { Logger } from '../utils/logger';
import axios from 'axios';

const execAsync = promisify(exec);
const readFile = promisify(fs.readFile);
const access = promisify(fs.access);

/**
 * OLAF configuration from olaf-config.json
 */
export interface OlafConfig {
    organization?: string;
    repo?: string;
    branch?: string;
    // Alternative format support
    'registry-repo'?: string;
}

/**
 * Resolved seed information
 */
export interface ResolvedSeed {
    organization: string;
    repo: string;
    branch: string;
    source: 'local-olaf' | 'global' | 'git-detected' | 'vscode-settings' | 'default';
}

/**
 * Service for resolving OLAF repository configuration using the same priority as the Go CLI:
 * 1. .olaf/olaf-config.json (local .olaf folder)
 * 2. ~/.olaf-global/olaf-config.json (global)
 * 3. Current Git repository detection (git remote get-url origin)
 * 4. VS Code settings (fallback/override)
 * 5. Defaults
 */
export class ConfigResolver {
    private static instance: ConfigResolver;
    private readonly logger: Logger;
    private readonly configFilename = 'olaf-config.json';

    private constructor() {
        this.logger = Logger.getInstance();
    }

    public static getInstance(): ConfigResolver {
        if (!ConfigResolver.instance) {
            ConfigResolver.instance = new ConfigResolver();
        }
        return ConfigResolver.instance;
    }

    /**
     * Resolve seed configuration using priority hierarchy
     */
    public async resolveSeed(verbose: boolean = false): Promise<ResolvedSeed> {
        const workspaceRoot = this.getWorkspaceRoot();
        const globalDir = path.join(os.homedir(), '.olaf-global');

        // Default fallback values
        const defaults: ResolvedSeed = {
            organization: 'AmadeusITGroup',
            repo: 'olaf',
            branch: 'main',
            source: 'default'
        };

        // Priority 1: .olaf/olaf-config.json (local)
        if (workspaceRoot) {
            const localConfig = path.join(workspaceRoot, '.olaf', this.configFilename);
            const seed = await this.loadAndValidateConfig(localConfig, 'local-olaf', verbose);
            if (seed) {
                return seed;
            }
        }

        // Priority 2: ~/.olaf-global/olaf-config.json (global)
        const globalConfig = path.join(globalDir, this.configFilename);
        const globalSeed = await this.loadAndValidateConfig(globalConfig, 'global', verbose);
        if (globalSeed) {
            return globalSeed;
        }

        // Priority 3: Current Git repository detection
        if (verbose) {
            this.logger.debug('No config file found, attempting Git repository detection');
        }
        const gitSeed = await this.detectCurrentGitRepo(verbose);
        if (gitSeed) {
            if (verbose) {
                this.logger.debug(`Detected Git repo ${gitSeed.organization}/${gitSeed.repo}@${gitSeed.branch}`);
            }
            // Validate the detected repository
            const isValid = await this.validateSeed(gitSeed.organization, gitSeed.repo, gitSeed.branch, verbose);
            if (isValid) {
                gitSeed.source = 'git-detected';
                // Auto-save detected config for future use
                if (workspaceRoot) {
                    await this.saveConfig(path.join(workspaceRoot, '.olaf', this.configFilename), gitSeed);
                }
                return gitSeed;
            } else if (verbose) {
                this.logger.warn(`Git repo validation failed for ${gitSeed.organization}/${gitSeed.repo}@${gitSeed.branch}`);
            }
        }

        // Priority 4: VS Code settings (fallback/override)
        const config = vscode.workspace.getConfiguration('olaf');
        const vscodeOwner = config.get<string>('repositoryOwner');
        const vscodeRepo = config.get<string>('repositoryName');
        const vscodeBranch = config.get<string>('branch');

        if (vscodeOwner && vscodeRepo) {
            const vscodeSeed: ResolvedSeed = {
                organization: vscodeOwner,
                repo: vscodeRepo,
                branch: vscodeBranch || 'main',
                source: 'vscode-settings'
            };
            
            if (verbose) {
                this.logger.debug(`Using VS Code settings: ${vscodeSeed.organization}/${vscodeSeed.repo}@${vscodeSeed.branch}`);
            }
            
            const isValid = await this.validateSeed(vscodeSeed.organization, vscodeSeed.repo, vscodeSeed.branch, verbose);
            if (isValid) {
                return vscodeSeed;
            }
        }

        // Priority 5: Defaults
        if (verbose) {
            this.logger.debug(`Using defaults: ${defaults.organization}/${defaults.repo}@${defaults.branch}`);
        }
        return defaults;
    }

    /**
     * Load and validate a config file
     */
    private async loadAndValidateConfig(
        configPath: string, 
        source: 'local-olaf' | 'global', 
        verbose: boolean
    ): Promise<ResolvedSeed | null> {
        try {
            await access(configPath, fs.constants.R_OK);
            const content = await readFile(configPath, 'utf8');
            const config: OlafConfig = JSON.parse(content);

            // Parse config (supports both formats)
            let organization = config.organization;
            let repo = config.repo;
            let branch = config.branch || 'main';

            // Support registry-repo format: "https://github.com/owner/repo"
            if (!organization && config['registry-repo']) {
                const parsed = this.parseGitHubUrl(config['registry-repo']);
                if (parsed) {
                    organization = parsed.owner;
                    repo = parsed.repo;
                }
            }

            if (!organization || !repo) {
                if (verbose) {
                    this.logger.warn(`Invalid config at ${configPath}: missing organization or repo`);
                }
                return null;
            }

            if (verbose) {
                this.logger.debug(`Loaded config from ${configPath}: ${organization}/${repo}@${branch}`);
            }

            // Validate the repository
            const isValid = await this.validateSeed(organization, repo, branch, verbose);
            if (!isValid) {
                if (verbose) {
                    this.logger.warn(`Config validation failed for ${configPath}`);
                }
                return null;
            }

            return {
                organization,
                repo,
                branch,
                source
            };
        } catch (error) {
            if (verbose && (error as any).code !== 'ENOENT') {
                this.logger.debug(`Failed to load config from ${configPath}: ${error}`);
            }
            return null;
        }
    }

    /**
     * Detect current Git repository
     */
    private async detectCurrentGitRepo(verbose: boolean): Promise<ResolvedSeed | null> {
        try {
            const workspaceRoot = this.getWorkspaceRoot();
            if (!workspaceRoot) {
                return null;
            }

            // Get git remote URL
            const { stdout: remoteUrl } = await execAsync('git remote get-url origin', { 
                cwd: workspaceRoot,
                encoding: 'utf8'
            });

            const trimmedUrl = remoteUrl.trim();
            if (!trimmedUrl) {
                return null;
            }

            // Parse GitHub URL
            const parsed = this.parseGitHubUrl(trimmedUrl);
            if (!parsed) {
                if (verbose) {
                    this.logger.debug(`Failed to parse GitHub URL: ${trimmedUrl}`);
                }
                return null;
            }

            // Get current branch
            const { stdout: branchOutput } = await execAsync('git rev-parse --abbrev-ref HEAD', {
                cwd: workspaceRoot,
                encoding: 'utf8'
            });

            let branch = branchOutput.trim();
            if (!branch || branch === 'HEAD') {
                branch = 'main'; // fallback for detached HEAD
            }

            return {
                organization: parsed.owner,
                repo: parsed.repo,
                branch,
                source: 'git-detected'
            };
        } catch (error) {
            if (verbose) {
                this.logger.debug(`Git repository detection failed: ${error}`);
            }
            return null;
        }
    }

    /**
     * Validate repository and branch existence via GitHub API
     * Also checks for OLAF registry files to confirm it's a valid OLAF repository
     */
    private async validateSeed(
        organization: string, 
        repo: string, 
        branch: string,
        verbose: boolean
    ): Promise<boolean> {
        try {
            // Check if repository exists
            const repoUrl = `https://api.github.com/repos/${organization}/${repo}`;
            const repoResponse = await axios.get(repoUrl, {
                headers: {
                    'Accept': 'application/vnd.github.v3+json',
                    'User-Agent': 'OLAF-VSCode-Extension/1.0.0'
                },
                validateStatus: (status) => status === 200 || status === 404,
                timeout: 5000
            });

            if (repoResponse.status === 404) {
                if (verbose) {
                    this.logger.debug(`Repository ${organization}/${repo} not found`);
                }
                return false;
            }

            // Check if branch exists
            const branchUrl = `https://api.github.com/repos/${organization}/${repo}/branches/${branch}`;
            const branchResponse = await axios.get(branchUrl, {
                headers: {
                    'Accept': 'application/vnd.github.v3+json',
                    'User-Agent': 'OLAF-VSCode-Extension/1.0.0'
                },
                validateStatus: (status) => status === 200 || status === 404,
                timeout: 5000
            });

            if (branchResponse.status === 404) {
                // Try fallback to 'main' branch
                if (branch !== 'main') {
                    const mainBranchUrl = `https://api.github.com/repos/${organization}/${repo}/branches/main`;
                    const mainResponse = await axios.get(mainBranchUrl, {
                        headers: {
                            'Accept': 'application/vnd.github.v3+json',
                            'User-Agent': 'OLAF-VSCode-Extension/1.0.0'
                        },
                        validateStatus: (status) => status === 200 || status === 404,
                        timeout: 5000
                    });

                    if (mainResponse.status === 200) {
                        if (verbose) {
                            this.logger.debug(`Branch ${branch} not found, using 'main' instead`);
                        }
                        return await this.validateOlafRegistry(organization, repo, 'main', verbose);
                    }
                }

                if (verbose) {
                    this.logger.debug(`Branch ${branch} not found in ${organization}/${repo}`);
                }
                return false;
            }

            // Validate it's an OLAF registry by checking for olaf-registry.json
            return await this.validateOlafRegistry(organization, repo, branch, verbose);
        } catch (error) {
            if (verbose) {
                this.logger.debug(`Validation failed for ${organization}/${repo}@${branch}: ${error}`);
            }
            return false;
        }
    }

    /**
     * Check if repository is a valid OLAF registry by verifying presence of registry files
     * Logic matches Go CLI: checks for olaf-registry.json first, then competency-collections.json as fallback
     */
    private async validateOlafRegistry(
        organization: string,
        repo: string,
        branch: string,
        verbose: boolean
    ): Promise<boolean> {
        try {
            // Primary check: olaf-registry.json (defines secondary repos and OSS usage)
            const registryUrl = `https://raw.githubusercontent.com/${organization}/${repo}/${branch}/.olaf/core/reference/olaf-registry.json`;
            const registryResponse = await axios.get(registryUrl, {
                validateStatus: (status) => status === 200 || status === 404,
                timeout: 5000
            });

            if (registryResponse.status === 200) {
                if (verbose) {
                    this.logger.debug(`Valid OLAF registry confirmed: ${organization}/${repo}@${branch} (has olaf-registry.json)`);
                }
                return true;
            }

            // Fallback check: competency-collections.json (minimal registry without secondary repos)
            const collectionsUrl = `https://raw.githubusercontent.com/${organization}/${repo}/${branch}/.olaf/core/reference/competency-collections.json`;
            const collectionsResponse = await axios.get(collectionsUrl, {
                validateStatus: (status) => status === 200 || status === 404,
                timeout: 5000
            });

            if (collectionsResponse.status === 200) {
                if (verbose) {
                    this.logger.debug(`Valid OLAF registry confirmed: ${organization}/${repo}@${branch} (has competency-collections.json)`);
                }
                return true;
            }

            if (verbose) {
                this.logger.debug(`Not a valid OLAF registry: ${organization}/${repo}@${branch} (missing registry files)`);
            }
            return false;
        } catch (error) {
            if (verbose) {
                this.logger.debug(`OLAF registry validation failed for ${organization}/${repo}@${branch}: ${error}`);
            }
            return false;
        }
    }

    /**
     * Parse GitHub URL to extract owner and repo
     */
    private parseGitHubUrl(url: string): { owner: string; repo: string } | null {
        const patterns = [
            // HTTPS: https://github.com/owner/repo.git or https://github.com/owner/repo
            /^https?:\/\/github\.com\/([^\/]+)\/([^\/\.]+)(\.git)?$/,
            // SSH: git@github.com:owner/repo.git or git@github.com:owner/repo
            /^git@github\.com:([^\/]+)\/([^\/\.]+)(\.git)?$/,
            // SSH with protocol: ssh://git@github.com/owner/repo.git
            /^ssh:\/\/git@github\.com\/([^\/]+)\/([^\/\.]+)(\.git)?$/
        ];

        for (const pattern of patterns) {
            const match = url.match(pattern);
            if (match) {
                return {
                    owner: match[1],
                    repo: match[2]
                };
            }
        }

        return null;
    }

    /**
     * Save config to file
     */
    private async saveConfig(configPath: string, seed: ResolvedSeed): Promise<void> {
        try {
            const dir = path.dirname(configPath);
            await fs.promises.mkdir(dir, { recursive: true });

            const config: OlafConfig = {
                organization: seed.organization,
                repo: seed.repo,
                branch: seed.branch
            };

            await fs.promises.writeFile(configPath, JSON.stringify(config, null, 2), 'utf8');
            this.logger.debug(`Saved config to ${configPath}`);
        } catch (error) {
            this.logger.warn(`Failed to save config to ${configPath}: ${error}`);
        }
    }

    /**
     * Get workspace root directory
     */
    private getWorkspaceRoot(): string | undefined {
        const workspaceFolders = vscode.workspace.workspaceFolders;
        return workspaceFolders && workspaceFolders.length > 0 
            ? workspaceFolders[0].uri.fsPath 
            : undefined;
    }
}
