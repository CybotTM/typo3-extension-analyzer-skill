# TYPO3 Extension Naming Standards

## Official TYPO3 Community Naming Conventions

### Extension Key (ext_key)
- **Format**: `snake_case` (lowercase with underscores)
- **Location**: Defined in `ext_emconf.php` as `$EM_CONF['extension_key']`
- **Requirements**:
  - Must be unique across all TYPO3 extensions
  - Only lowercase letters, numbers, and underscores
  - Must start with a letter
  - No consecutive underscores
- **Examples**: `contexts`, `rte_ckeditor_image`, `typo3_forum`
- **Modern Note**: Not required for composer-only extensions (TYPO3 v11+)

### Composer Package Name
- **Format**: `vendor/package` (kebab-case for package part)
- **Location**: Defined in `composer.json` as `"name": "vendor/package"`
- **Requirements**:
  - Vendor must be lowercase
  - Package must be lowercase with hyphens
  - No underscores in package name
  - Must be unique on Packagist
- **Examples**: `netresearch/contexts`, `netresearch/rte-ckeditor-image`
- **Standard**: PSR-4 autoloading conventions

### Git Repository Name
- **Format**: `kebab-case` (lowercase with hyphens)
- **Recommendations**:
  - Should match composer package name (without vendor prefix)
  - Optional `t3x-` prefix to identify TYPO3 extensions
  - Use hyphens consistently, avoid underscores
  - Should be descriptive and match package name
- **Examples**: `t3x-contexts`, `t3x-rte-ckeditor-image`

## Naming Relationship Patterns

### Ideal Pattern (Netresearch Standard)
```
Git Repo:     t3x-contexts
Composer:     netresearch/contexts
Extension Key: contexts
```

### Legacy Pattern (Mixed Separators - AVOID)
```
Git Repo:     typo3_forum  (❌ uses underscores)
Composer:     netresearch/typo3-forum  (uses hyphens)
Extension Key: typo3_forum  (uses underscores)
```

## Compliance Levels

### ✅ Compliant
- Consistent separator usage (all hyphens or all underscores)
- Composer package matches git repo pattern
- Extension key follows snake_case when present
- Published on at least one platform (Packagist or TER)

### ⚠️ Needs Improvement
- Naming is consistent but not published
- Minor mismatches between git/composer names
- Unpublished despite having composer.json

### 🔴 Critical
- **Mixed separators in git repo name** (e.g., `typo3_forum_something`)
- Major inconsistencies across naming schemes
- Published with wrong vendor attribution

## Modern TYPO3 Extension Best Practices

### Composer-Only Extensions (TYPO3 v11+)
Modern TYPO3 extensions can omit `ext_emconf.php` entirely:
- Extension key not required for composer-based installations
- All metadata defined in `composer.json`
- PSR-4 autoloading replaces TER dependency
- Packagist publication preferred over TER

### Publication Platforms

#### Packagist (Primary - Modern)
- **Required for**: Composer-based installations
- **Standard**: PSR-4 autoloading, semantic versioning
- **Advantage**: Automated dependency resolution
- **URL**: https://packagist.org/

#### TER (Legacy - Optional)
- **Required for**: Extension Manager installations (TYPO3 v10 and below)
- **Standard**: Extension keys, manual uploads
- **Declining**: Modern TYPO3 projects use Composer
- **URL**: https://extensions.typo3.org/

## Netresearch Extension Standards

### Required Standards
1. **Git repository**: Use `t3x-` prefix with kebab-case
2. **Composer package**: Must be `netresearch/[package-name]`
3. **No mixed separators**: Consistent hyphen usage
4. **Packagist publication**: All public extensions must be published
5. **Semantic versioning**: Follow semver for version tags

### Recommended Patterns
1. Keep names short and descriptive
2. Match composer package to git repo (minus t3x- prefix)
3. Use lowercase throughout
4. Avoid abbreviations unless widely recognized
5. Document extension purpose in composer.json description

## Compliance Assessment Criteria

### Critical Issues (Red Flag)
- Mixed separators in repository name
- Wrong vendor attribution (not netresearch/*)
- Security vulnerabilities in published versions

### Needs Improvement (Yellow Flag)
- Naming inconsistencies (minor)
- Unpublished despite having composer.json
- Missing or incomplete documentation

### Compliant (Green Flag)
- Consistent naming across all platforms
- Published on appropriate platforms
- Follows all Netresearch standards
- Active maintenance and updates
