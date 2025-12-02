# Class Refactoring Plan: installationManager.ts

# Refactoring Analysis: installationManager.ts

## 1. Current Structure Analysis

### InstallationManager Class
- **Purpose**: Manages the complete lifecycle of bundle installations across different IDE platforms (VSCode, Windsurf, Kiro, Cursor)
- **Size**: 555 lines, 19 methods, 3 properties
- **Pattern**: Singleton pattern implementation
- **Responsibilities**:
  1. Bundle extraction and installation (zip file handling)
  2. File system operations (directory creation, cleanup, empty directory pruning)
  3. Installation metadata management
  4. Platform-specific configuration updates (4 different IDEs)
  5. Installation state queries
  6. Uninstallation operations

### Key Observations
- **God Class**: At 555 lines and 19 methods, this class handles too many responsibilities
- **Mixed Concerns**: File system operations, configuration management, and installation orchestration are intertwined
- **Platform-Specific Logic**: 4 separate platform update methods suggest a missing abstraction

## 2. Code Smells & Issues

### Critical Issues

**🔴 God Class (High Severity)**
- 555 lines, 19 methods - well beyond maintainability thresholds
- Handles 5+ distinct responsibilities

**🔴 Long Methods (High Severity)**
- `extractBundle`: 112 lines, complexity 10 - extremely long method handling zip extraction
- `installBundle`: 75 lines, complexity 4 - orchestrates too many operations
- `pruneEmptyDirs`: 78 lines, complexity 7 - complex directory traversal logic
- `uninstall`: 62 lines, complexity 7 - mixed cleanup and configuration logic

**🟡 Feature Envy (Medium Severity)**
- File system operations (`ensureDirectoryExists`, `removeIfEmpty`, `removeEmptyParentsRecursively`, `pruneEmptyDirs`) belong in a separate utility class
- Metadata operations (`createInstallationMetadata`, `readInstallationMetadata`) are data access concerns
- Platform configuration methods (4 separate `update*Configuration` methods) suggest missing strategy pattern

**🟡 Poor Abstraction (Medium Severity)**
- Platform-specific configuration updates are hardcoded as separate methods instead of using a strategy/factory pattern
- `updatePlatformConfiguration` acts as a router but doesn't abstract the differences

**🟡 High Complexity (Medium Severity)**
- `extractBundle` (complexity 10) - right at the threshold, contains nested error handling and progress tracking

**🟡 Missing Single Responsibility**
- Installation orchestration mixed with low-level file operations
- Configuration management mixed with installation logic

## 3. Recommended Refactorings

### Refactoring 1: Extract File System Service
- **Type**: Extract Class
- **From**: `InstallationManager` (555 lines, 19 methods)
- **To**: New file `FileSystemService.ts`
- **Methods to move**: 
  - `ensureDirectoryExists`
  - `removeIfEmpty`
  - `removeEmptyParentsRecursively`
  - `pruneEmptyDirs`
- **Reason**: File system operations are a distinct, reusable concern. These methods are self-contained and don't depend on installation-specific logic
- **Risk**: Low - methods are pure utilities with clear contracts
- **New Dependencies**: `InstallationManager` → `FileSystemService`
- **Line Reduction**: ~127 lines moved out

### Refactoring 2: Extract Bundle Extraction Service
- **Type**: Extract Class
- **From**: `InstallationManager`
- **To**: New file `BundleExtractionService.ts`
- **Methods to move**:
  - `extractBundle` (112 lines - the longest method)
- **Reason**: Zip extraction is a complex, standalone operation with its own error handling and progress tracking. High complexity (10) warrants isolation
- **Risk**: Medium - complex method but self-contained; needs careful testing of progress callbacks
- **New Dependencies**: `InstallationManager` → `BundleExtractionService`
- **Line Reduction**: ~112 lines moved out

### Refactoring 3: Extract Installation Metadata Repository
- **Type**: Extract Class
- **From**: `InstallationManager`
- **To**: New file `InstallationMetadataRepository.ts`
- **Methods to move**:
  - `createInstallationMetadata`
  - `readInstallationMetadata`
  - `getInstallationInfo`
  - `isInstalled`
  - `getInstalledScopes`
- **Reason**: Metadata persistence is a data access concern, separate from business logic. Follows Repository pattern
- **Risk**: Low - these are pure data access methods
- **New Dependencies**: `InstallationManager` → `InstallationMetadataRepository`
- **Line Reduction**: ~53 lines moved out

### Refactoring 4: Extract Platform Configuration Strategy
- **Type**: Extract Interface + Strategy Pattern
- **From**: `InstallationManager`
- **To**: New files:
  - `IPlatformConfigurationStrategy.ts` (interface)
  - `VSCodeConfigurationStrategy.ts`
  - `WindsurfConfigurationStrategy.ts`
  - `KiroConfigurationStrategy.ts`
  - `CursorConfigurationStrategy.ts`
  - `PlatformConfigurationFactory.ts`
- **Methods to move**:
  - `updatePlatformConfiguration` (refactored to use strategy)
  - `updateVSCodeConfiguration`
  - `updateWindsurfConfiguration`
  - `updateKiroConfiguration`
  - `updateCursorConfiguration`
- **Reason**: Platform-specific logic violates Open/Closed Principle. Strategy pattern makes adding new platforms easy
- **Risk**: Medium - changes architectural pattern, but methods are simple (complexity 1-2)
- **New Dependencies**: `InstallationManager` → `PlatformConfigurationFactory` → strategies
- **Line Reduction**: ~48 lines moved out (replaced with factory call)

### Refactoring 5: Simplify Core Installation Manager
- **Type**: Method Decomposition + Facade Pattern
- **Target**: `installBundle`, `uninstall`
- **Reason**: After extracting services, these orchestrator methods become cleaner facades over extracted services
- **Risk**: Low - simplification using already-extracted dependencies
- **Expected Result**: Core manager becomes ~200 lines focusing on orchestration

## 4. Implementation Strategy

### Phase 1: Low-Risk Extractions (Week 1)
1. **Extract FileSystemService** - Start with pure utilities
   - Create `FileSystemService.ts`
   - Move 4 file system methods
   - Update tests to use new service
   - Inject into `InstallationManager`
   
2. **Extract InstallationMetadataRepository** - Data access layer
   - Create repository class
   - Move 5 metadata methods
   - Add unit tests for repository
   - Update `InstallationManager` to use repository

### Phase 2: Medium-Risk Extraction (Week 2)
3. **Extract BundleExtractionService**
   - Isolate `extractBundle` with all its complexity
   - Comprehensive testing of progress callbacks and error handling
   - Integration tests with real zip files

### Phase 3: Architectural Improvement (Week 3)
4. **Implement Platform Configuration Strategy**
   - Create interface and strategies
   - Build factory
   - Migrate existing methods
   - Add tests for each strategy
   - Easy to add new platforms in future

### Phase 4: Refinement (Week 4)
5. **Refactor orchestrator methods**
   - Simplify `installBundle` using extracted services
   - Simplify `uninstall` using extracted services
   - End-to-end integration tests

### Testing Strategy
- **After each refactoring**: Run existing test suite to ensure no regression
- **Unit tests**: For each new service/strategy in isolation
- **Integration tests**: Verify services work together correctly
- **Backward compatibility**: Maintain public API of `InstallationManager.getInstance()`

## 5. New File Structure

```
src/
├── services/
│   ├── installation/
│   │   ├── InstallationManager.ts           (~200 lines, orchestration only)
│   │   ├── BundleExtractionService.ts       (~120 lines, zip handling)
│   │   ├── InstallationMetadataRepository.ts (~80 lines, data access)
│   │   └── FileSystemService.ts             (~140 lines, file operations)
│   │
│   └── platformConfiguration/
│       ├── IPlatformConfigurationStrategy.ts (~15 lines, interface)
│       ├── PlatformConfigurationFactory.ts   (~40 lines, factory)
│       ├── strategies/
│       │   ├── VSCodeConfigurationStrategy.ts    (~25 lines)
│       │   ├── WindsurfConfigurationStrategy.ts  (~25 lines)
│       │   ├── KiroConfigurationStrategy.ts      (~25 lines)
│       │   └── CursorConfigurationStrategy.ts    (~25 lines)
│       └── index.ts                          (barrel export)
│
├── types/
│   └── installation.ts                       (shared types)
│
└── utils/
    └── logger.ts                             (existing)
```

**Line Count Transformation**:
- Before: 1 file × 589 lines = 589 lines
- After: 11 files × ~550 lines total (slight increase due to interfaces/abstractions)
- **Key Metric**: Largest file reduced from 555 → ~200 lines (64% reduction)

## 6. Dependency Injection Pattern

```typescript
// IPlatformConfigurationStrategy.ts
export interface IPlatformConfigurationStrategy {
  updateConfiguration(scope: InstallationScope, installationPath: string): Promise<void>;
  clearConfiguration(scope: InstallationScope): Promise<void>;
}

// PlatformConfigurationFactory.ts
export class PlatformConfigurationFactory {
  private strategies: Map<string, IPlatformConfigurationStrategy>;
  
  constructor() {
    this.strategies = new Map([
      ['vscode', new VSCodeConfigurationStrategy()],
      ['windsurf', new WindsurfConfigurationStrategy()],
      ['kiro', new KiroConfigurationStrategy()],
      ['cursor', new CursorConfigurationStrategy()]
    ]);
  }
  
  getStrategy(platform: string): IPlatformConfigurationStrategy {
    const strategy = this.strategies.get(platform);
    if (!strategy) {
      throw new Error(`Unknown platform: ${platform}`);
    }
    return strategy;
  }
}

// InstallationManager.ts (refactored)
export class InstallationManager {
  private static instance: InstallationManager;
  private logger: Logger;
  private platformDetector: PlatformDetector;
  
  // Injected dependencies
  private fileSystemService: FileSystemService;
  private extractionService: BundleExtractionService;
  private metadataRepository: InstallationMetadataRepository;
  private configurationFactory: PlatformConfigurationFactory;

  private constructor(
    fileSystemService?: FileSystemService,
    extractionService?: BundleExtractionService,
    metadataRepository?: InstallationMetadataRepository,
    configurationFactory?: PlatformConfigurationFactory
  ) {
    this.logger = Logger.getInstance();
    this.platformDetector = PlatformDetector.getInstance();
    
    // Allow injection for testing, use defaults otherwise
    this.fileSystemService = fileSystemService || new FileSystemService();
    this.extractionService = extractionService || new BundleExtractionService();
    this.metadataRepository = metadataRepository || new InstallationMetadataRepository();
    this.configurationFactory = configurationFactory || new PlatformConfigurationFactory();
  }

  public static getInstance(): InstallationManager {
    if (!InstallationManager.instance) {
      InstallationManager.instance = new InstallationManager();
    }
    return InstallationManager.instance;
  }

  // Simplified orchestration
  public async installBundle(
    bundleBuffer: Buffer,
    bundleInfo: BundleInfo,
    scope: InstallationScope,
    onProgress?: (progress: number) => void
  ): Promise<InstallationResult> {
    try {
      const platform = this.platformDetector.detect();
      const installationPath = path.join(scope.path, '.olaf', 'installations', platform);
      
      // Use extracted services
      await this.fileSystemService.ensureDirectoryExists(installationPath);
      
      const installedFiles = await this.extractionService.extractBundle(
        bundleBuffer,
        installationPath,
        onProgress
      );
      
      await this.metadataRepository.createMetadata(
        installationPath,
        bundleInfo,
        scope,
        platform,
        installedFiles
      );
      
      const strategy = this.configurationFactory.getStrategy(platform);
      await strategy.updateConfiguration(scope, installationPath);
      
      return {
        success: true,
        installationPath,
        installedFiles
      };
    } catch (error) {
      this.logger.error('Installation failed', error);
      throw error;
    }
  }

  public async uninstall(scope: InstallationScope): Promise<boolean> {
    try {
      const metadata = await this.metadataRepository.readMetadata(scope);
      if (!metadata) return false;
      
      // Clear platform configuration
      const strategy = this.configurationFactory.getStrategy(metadata.platform);
      await strategy.clearConfiguration(scope);
      
      // Remove files
      await this.fileSystemService.removeDirectory(metadata.installationPath);
      
      // Cleanup empty directories
      await this.fileSystemService.pruneEmptyDirs(scope);
      
      return true;
    } catch (error) {
      this.logger.error('Uninstallation failed', error);
      return false;
    }
  }

  // Delegate methods
  public async getInstallationInfo(scope: InstallationScope): Promise<any | null> {
    return this.metadataRepository.getInfo(scope);
  }

  public async isInstalled(scope: InstallationScope): Promise<boolean> {
    return this.metadataRepository.isInstalled(scope);
  }

  public async getInstalledScopes(): Promise<InstallationScope[]> {
    return this.metadataRepository.getInstalledScopes();
  }
}
```

## 7. Risk Assessment

### High-Risk Areas

**🔴 Bundle Extraction Service (Medium-High Risk)**
- **Risk**: Complex method with 10 cyclomatic complexity, handles streams and callbacks
- **Mitigation**:
  - Extensive unit tests with mock zip files
  - Test progress callback behavior
  - Test error scenarios (corrupted zips, permission errors)
  - Integration tests with real bundle files
  - Gradual rollout with feature flag

**🔴 Platform Strategy Migration (Medium Risk)**
- **Risk**: Architectural change affects all platform-specific logic
- **Mitigation**:
  - Implement strategies one platform at a time
  - Keep old methods temporarily with deprecation warnings
  - A/B testing in different environments
  - Rollback plan: simple to revert to old methods

### Medium-Risk Areas

**🟡 Metadata Repository**
- **Risk**: Changes to file I/O patterns
- **Mitigation**: Mock file system in tests, validate metadata format compatibility

**🟡 Singleton Pattern Compatibility**
- **Risk**: Dependency injection might conflict with singleton
- **Mitigation**: Constructor injection with optional parameters maintains singleton while enabling testing

### Low-Risk Areas

**🟢 File System Service**
- Pure utility methods, easy to test in isolation

### Testing Requirements

```typescript
// Example test structure
describe('InstallationManager (Refactored)', () => {
  let manager: InstallationManager;
  let mockFileSystem: FileSystemService;
  let mockExtraction: BundleExtractionService;
  let mockMetadata: InstallationMetadataRepository;
  let mockConfigFactory: PlatformConfigurationFactory;

  beforeEach(() => {
    // Inject mocks for testing
    mockFileSystem = createMock<FileSystemService>();
    mockExtraction = createMock<BundleExtractionService>();
    mockMetadata = createMock<InstallationMetadataRepository>();
    mockConfigFactory = createMock<PlatformConfigurationFactory>();
    
    manager = new InstallationManager(
      mockFileSystem,
      mockExtraction,
      mockMetadata,
      mockConfigFactory
    );
  });

  it('should orchestrate installation correctly', async () => {
    // Test orchestration logic in isolation
  });
});
```

### Breaking Changes
- **None for public API**: `InstallationManager.getInstance()` remains unchanged
- **Internal**: Private methods moved to new services (not a breaking change)
- **Configuration**: New classes require proper initialization, but handled by singleton

### Rollback Strategy
1. Keep original file as `installationManager.legacy.ts` during migration
2. Feature flag to switch between old and new implementation
3. Gradual migration: extract services but keep them in same file initially
4. Move to separate files only after validation

---

## Summary

This refactoring transforms a 555-line God Class into a clean, maintainable architecture:

✅ **Separation of Concerns**: 5 distinct services handling specific responsibilities  
✅ **SOLID Principles**: Single Responsibility, Open/Closed (via Strategy), Dependency Inversion  
✅ **Testability**: Dependency injection enables isolated unit testing  
✅ **Extensibility**: Adding new platforms requires only a new strategy class  
✅ **Maintainability**: Largest file reduced from 555 → 200 lines  

**Total Effort**: ~4 weeks with phased approach minimizing risk