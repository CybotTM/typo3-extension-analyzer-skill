---
name: typo3-extension-analyzer
description: Analyze TYPO3 extension repositories for naming compliance, publication status, documentation availability, and Netresearch convention adherence. Generates interactive branded dashboards with clickable links to Packagist/TER/Docs. Use when assessing TYPO3 extension naming patterns, checking publication status, verifying documentation, or creating Netresearch-branded analysis reports. Strict extension key validation (NO guessing), prioritizes missing publication as CRITICAL, and checks Netresearch nr_* convention.
---

# TYPO3 Extension Analyzer

## Overview

This skill analyzes TYPO3 extension repositories to assess naming compliance with community standards, verify publication status on Packagist and TER (TYPO3 Extension Repository), check documentation availability, and generate interactive HTML dashboards with Netresearch branding. The skill automates the complete workflow from repository discovery through compliance assessment to final report generation.

## Version 4.0 - Key Improvements

**Version**: 4.0-comprehensive (November 2025)

**Critical Fixes**:
1. **Extension Key Validation**: Now strictly validates extension keys - NO guessing allowed
   - Must be explicitly defined in `ext_emconf.php` OR `composer.json` extra
   - Repositories without defined extension keys are skipped (not TYPO3 extensions)
   - If defined in both places, they must match exactly
2. **TER Detection**: Improved detection with robust 404 checking
   - Multiple validation checks for extension existence
   - Proper handling of redirects and error pages
3. **Compliance Prioritization**: Fixed incorrect priority order
   - **CRITICAL** = Missing publication (was incorrectly minor)
   - **WARNING** = Naming issues (was incorrectly critical)
   - Publication issues are now the PRIMARY concern
4. **Naming Compliance Assessment**: Fixed to check BOTH format AND Netresearch conventions
   - Now properly validates nr_/nr- prefix requirements
   - Marks extensions without Netresearch prefix as "info" (legacy) instead of "compliant"
   - Ensures green indicators only for full compliance (format + convention)
   - Legacy extensions correctly identified with blue info indicators

**New Features**:
1. **Documentation Checking**: Verifies docs.typo3.org availability
   - Checks `https://docs.typo3.org/p/{vendor}/{package}/main/en-us/`
   - Uses GET requests (docs.typo3.org blocks HEAD)
2. **Netresearch Convention**: Validates internal naming standards
   - Checks for `nr_`/`nr-` prefix across all naming dimensions
   - Marks legacy extensions with explanation note
3. **Ownership Distinction**: Color-coded publication status
   - Green = Netresearch control (netresearch/*, Netresearch author)
   - Yellow = Published elsewhere
   - Grey = Not published
4. **Clickable Links**: Dashboard includes direct links to:
   - Packagist packages
   - TER extension pages
   - Official documentation
5. **Official Logo**: Uses authentic Netresearch "[n]" symbol from brand guidelines

**Data Quality**:
- Reduced from 34 false positives to 14 actual TYPO3 extensions
- Zero extension key mismatches (strict validation)
- Accurate publication status tracking
- Complete URL references for all external resources

## When to Use This Skill

Activate this skill when:
- Analyzing TYPO3 extension repositories for naming conventions
- Auditing extension publication status on Packagist and/or TER
- Checking official TYPO3 documentation availability (docs.typo3.org)
- Verifying Netresearch naming convention compliance (nr_* prefix)
- Generating compliance reports prioritizing publication over naming issues
- Creating interactive dashboards with clickable links to external resources
- Assessing naming consistency across git repos, composer packages, and extension keys
- Distinguishing Netresearch-controlled vs external publications
- Filtering out forked extensions to focus on organization-owned code
- Applying official Netresearch branding to TYPO3 extension documentation

## Core Capabilities

### 1. Repository Discovery and Metadata Extraction

**Purpose**: Automatically discover TYPO3 extension repositories and extract naming metadata.

**Process**:
1. Use GitHub CLI to list all repositories in the target organization
2. Filter repositories to identify TYPO3 extensions (via `t3x-` prefix or TYPO3-related patterns)
3. Extract metadata from each repository:
   - Git repository name
   - Composer package name (from `composer.json`)
   - Extension key - **STRICT VALIDATION**: Must be explicitly defined in:
     - `ext_emconf.php` as `$EM_CONF['extension_key']`, OR
     - `composer.json` as `extra.typo3/cms.extension-key` or `extra.typo3.extension-key`
     - **NO GUESSING** - repositories without defined extension keys are skipped
     - If defined in both places, they must match exactly
4. Filter out forked extensions by checking composer vendor (keep only `netresearch/*`)

**Implementation**:
```bash
# Run the analysis script
python3 ${CLAUDE_SKILL_DIR}/scripts/analyze_extensions.py --org netresearch --output extensions_analysis.json
```

**Script**: `scripts/analyze_extensions.py`
- Handles GitHub API authentication via `gh` CLI
- Extracts composer.json and ext_emconf.php content
- Filters non-netresearch vendors automatically
- Generates structured JSON output

### 2. Publication Status Verification

**Purpose**: Check if extensions are published on Packagist, TER, and docs.typo3.org with accurate metadata.

**Platforms Checked**:
- **Packagist** (packagist.org): Modern composer-based distribution
  - Checks publication status
  - Retrieves total download counts
  - Validates package is accessible
  - **Distinguishes ownership**: Green=Netresearch control (netresearch/*), Yellow=published elsewhere
- **TER** (extensions.typo3.org): Legacy TYPO3 Extension Repository
  - Checks if extension page exists (robust 404 detection)
  - Validates extension is publicly accessible
  - **Distinguishes ownership**: Green=Netresearch author, Yellow=published by others
- **Documentation** (docs.typo3.org): Official TYPO3 documentation
  - Checks if documentation exists at `https://docs.typo3.org/p/{vendor}/{package}/main/en-us/`
  - Uses GET requests (docs.typo3.org blocks HEAD requests)
  - Validates page exists (not 404)

**Implementation**:
The `analyze_extensions.py` script automatically checks all three platforms for each extension:
- Packagist: Queries `repo.packagist.org` API and `packagist.org/packages/*/stats.json`
- TER: HTTP checks to `extensions.typo3.org/extension/{ext_key}`
- Documentation: GET requests to `docs.typo3.org/p/{vendor}/{package}/main/en-us/`

**Output Data Structure**:
```json
{
  "publication": {
    "packagist": {
      "published": true,
      "downloads": 907042,
      "netresearch_control": true,
      "url": "https://packagist.org/packages/netresearch/rte-ckeditor-image"
    },
    "ter": {
      "published": true,
      "netresearch_control": true,
      "url": "https://extensions.typo3.org/extension/rte_ckeditor_image"
    },
    "docs": {
      "exists": true,
      "url": "https://docs.typo3.org/p/netresearch/rte-ckeditor-image/main/en-us/"
    }
  }
}
```

### 3. Naming Compliance Assessment

**Purpose**: Evaluate extensions against TYPO3 community naming standards with **correct prioritization**.

**Standards Reference**: See `references/typo3_naming_standards.md` for complete guidelines.

**Compliance Priority** (Most to Least Critical):
1. **CRITICAL** (Red 🔴): Missing publication
   - Has composer.json but NOT published on Packagist
   - NOT published on TER (TYPO3 Extension Repository)
   - **These are the PRIMARY concerns**
2. **WARNING** (Orange ⚠): Naming convention issues
   - Git repo name mixes hyphens and underscores
   - Does not follow Netresearch naming convention (nr_ prefix)
   - Repository/composer package name inconsistencies
3. **INFO** (Blue ℹ): Minor issues
   - Git repo uses underscores (hyphens preferred)
   - No documentation on docs.typo3.org
4. **Compliant** (Green ✓): Fully compliant
   - Published on both Packagist and TER
   - Follows all naming conventions
   - Documentation available

**Key Compliance Checks**:
1. **Missing publication** (CRITICAL): Extension should be publicly available
2. **Mixed separators** (WARNING): Git repo name mixes hyphens and underscores
3. **Netresearch convention** (WARNING): Should follow nr_/nr- prefix pattern
4. **Extension key format**: Follows snake_case when present (or N/A for modern extensions)

**Implementation**:
Compliance assessment happens automatically in `analyze_extensions.py` via the `assess_overall_compliance()` function. Each extension receives:
- `compliance`: Status level (critical/warning/info/compliant)
- `compliance_detail`: Human-readable explanation of issues
- `all_issues`: Complete list of all identified issues

**Example Output**:
```json
{
  "compliance": "warning",
  "compliance_detail": "Git repo name mixes hyphens and underscores; Does not follow Netresearch naming convention (nr_ prefix)",
  "all_issues": [
    "Git repo name mixes hyphens and underscores",
    "Does not follow Netresearch naming convention (nr_ prefix)"
  ]
}
```

### 3a. Netresearch Convention Checking

**Purpose**: Verify extensions follow internal Netresearch naming conventions.

**Convention Rules**:
- **Repository name**: Should use `t3x-nr-*` prefix (e.g., `t3x-nr-contexts`)
- **Composer package**: Should use `netresearch/nr-*` (e.g., `netresearch/nr-contexts`)
- **Extension key**: Should use `nr_*` prefix (e.g., `nr_contexts`)

**Legacy Extensions**:
Extensions that predate this convention (e.g., `t3x-contexts`, `contexts`) are marked with:
```json
{
  "netresearch_convention": {
    "follows_convention": false,
    "issues": ["Extension key 'contexts' lacks 'nr_' prefix"],
    "note": "Legacy extensions may predate this convention"
  }
}
```

**Benefits**:
- Clear identification of Netresearch-owned extensions
- Avoids naming conflicts with community extensions
- Consistent branding across all platforms

### 4. Interactive Dashboard Generation

**Purpose**: Create a user-friendly, branded HTML interface for browsing analysis results.

**Dashboard Features**:
- **Statistics cards**: Total repos, publication rates, download counts, documentation count
- **Search**: Real-time filtering by extension name or key
- **Filters**: Publication status (Packagist, TER, Both, Documentation)
- **Sorting**: By name, compliance, or downloads
- **Tooltips**: Hover over badges and N/A values for explanations
- **Number formatting**: Large numbers abbreviated (970k, 1.2M)
- **Responsive design**: Works on desktop, tablet, and mobile
- **Clickable Links**: Direct links to:
  - Packagist packages (Green=Netresearch control, Yellow=published elsewhere)
  - TER extension pages (Green=Netresearch author, Yellow=published elsewhere)
  - Official documentation on docs.typo3.org
- **Official Netresearch Logo**: Uses authentic "[n]" symbol from brand guidelines

**Branding**: See `references/netresearch_branding.md` for complete guidelines.

**Key Design Elements**:
- Primary color: Turquoise (#2F99A4)
- Accent color: Orange (#FF4D00)
- Typography: Raleway (headlines), Open Sans (body)
- Official Netresearch logo with authentic "[n]" symbol (white on turquoise)
- Status badges color-coded by compliance level:
  - Red 🔴 = Critical (missing publication)
  - Orange ⚠ = Warning (naming issues)
  - Blue ℹ = Info (minor issues)
  - Green ✓ = Compliant
- Publication links color-coded by ownership:
  - Green ✓ = Netresearch control
  - Yellow ✓ = Published elsewhere
  - Grey ✗ = Not published

**Template**: `assets/dashboard_template.html`
This is a complete, working HTML template with:
- Embedded CSS (no external dependencies)
- JavaScript for filtering, sorting, and search
- Tooltip implementation for status explanations
- Number formatting function (k/M abbreviations)
- Responsive layout with mobile breakpoints

**Usage**:
1. Generate JSON data using `scripts/analyze_extensions.py`
2. Copy `assets/dashboard_template.html` as base
3. Update the `fetch()` call to load your JSON file
4. Customize title, descriptions, or styling as needed

**JSON Integration**:
The dashboard expects JSON in this format:
```json
{
  "meta": {
    "generated": "2025-11-06T10:57:33+01:00",
    "organization": "netresearch",
    "version": "4.0-comprehensive",
    "rules": {
      "extension_key": "Must be defined in ext_emconf.php OR composer.json extra - NO guessing",
      "compliance_priority": "CRITICAL=missing publication, WARNING=naming issues, INFO=minor issues",
      "netresearch_convention": "t3x-nr-* / netresearch/nr-* / nr_* prefix expected"
    }
  },
  "statistics": {
    "total_extensions": 14,
    "compliance": {
      "critical": 6,
      "warning": 4,
      "compliant": 4
    },
    "publication": {
      "packagist": 11,
      "packagist_netresearch": 11,
      "ter": 10,
      "ter_netresearch": 10,
      "has_docs": 1
    },
    "quality": {
      "ext_key_mismatches": 0,
      "follows_netresearch_convention": 6,
      "total_downloads": 937678
    }
  },
  "extensions": [
    {
      "repo_name": "t3x-rte_ckeditor_image",
      "git_url": "https://github.com/netresearch/t3x-rte_ckeditor_image",
      "composer_name": "netresearch/rte-ckeditor-image",
      "ext_key": "rte_ckeditor_image",
      "ext_key_source": "ext_emconf.php and composer.json (matching)",
      "ext_key_mismatch": false,
      "netresearch_convention": {
        "follows_convention": false,
        "issues": ["Extension key 'rte_ckeditor_image' lacks 'nr_' prefix"],
        "note": "Legacy extensions may predate this convention"
      },
      "compliance": "warning",
      "compliance_detail": "Git repo name mixes hyphens and underscores; Does not follow Netresearch naming convention (nr_ prefix)",
      "all_issues": [...],
      "publication": {
        "packagist": {
          "published": true,
          "downloads": 907042,
          "netresearch_control": true,
          "url": "https://packagist.org/packages/netresearch/rte-ckeditor-image"
        },
        "ter": {
          "published": true,
          "netresearch_control": true,
          "url": "https://extensions.typo3.org/extension/rte_ckeditor_image"
        },
        "docs": {
          "exists": true,
          "url": "https://docs.typo3.org/p/netresearch/rte-ckeditor-image/main/en-us/"
        }
      }
    }
  ]
}
```

### 5. Detailed Explanations and Tooltips

**Purpose**: Provide context for technical decisions and status assessments.

**Implementation Patterns**:

**Extension Key N/A**:
When an extension shows `ext_key: "N/A"`, include `ext_key_note`:
```json
{
  "ext_key": "N/A",
  "ext_key_note": "Composer-only extension (no ext_emconf.php, not needed for modern TYPO3)"
}
```

Dashboard displays: `<span title="Composer-only extension...">N/A</span>`

**Compliance Status Details**:
Every compliance status includes `compliance_detail`:
```json
{
  "compliance": "critical",
  "compliance_detail": "Git repo name mixes hyphens and underscores; Has composer.json but not published on Packagist"
}
```

Dashboard displays as tooltip on badge hover.

**Number Abbreviations**:
Large numbers formatted with k/M suffixes:
- 949,695 → "950k"
- 1,234,567 → "1.2M"
- Removes trailing .0 (1.0M → 1M)

Implemented in dashboard's `formatNumber()` function.

## Workflow: Complete Analysis

**Step 1: Prepare Environment**
Ensure GitHub CLI is authenticated:
```bash
gh auth status
# If not authenticated: gh auth login
```

**Step 2: Run Analysis Script**
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/analyze_extensions.py --org netresearch --output extensions_analysis.json
```

This generates a complete JSON dataset with:
- All extension metadata
- Publication status for Packagist and TER
- Compliance assessments
- Download statistics
- Filtered to exclude forked extensions

**Step 3: Review JSON Output**
Inspect `extensions_analysis.json` for:
- Total extension count
- Publication statistics
- Critical compliance issues
- Highest download counts

**Step 4: Generate Dashboard**
1. Copy `assets/dashboard_template.html` to project directory
2. Rename to desired filename (e.g., `typo3-extensions-dashboard.html`)
3. Ensure JSON file is in same directory or update fetch path
4. Open HTML in browser or deploy to web server

**Step 5: Deploy (Optional)**
For web deployment:
```bash
scp typo3-extensions-dashboard.html extensions_analysis.json user@server:/path/to/webroot/
```

Note: Serving via HTTP avoids CORS issues with local file:// protocol.

## Common Customizations

### Filtering Different Organizations
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/analyze_extensions.py --org mycompany --output mycompany_analysis.json
```

### Adjusting Number Formatting
Edit the `formatNumber()` function in the dashboard template:
```javascript
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1).replace(/\.0$/, '') + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(1).replace(/\.0$/, '') + 'k';
    }
    return num.toLocaleString('en-US');
}
```

### Customizing Branding
Refer to `references/netresearch_branding.md` for:
- Color palette and CSS variables
- Typography specifications
- Logo implementation
- Component styling patterns

### Adding More Compliance Rules
Edit `assess_compliance()` in `scripts/analyze_extensions.py`:
```python
def assess_compliance(repo_name, composer_name, ext_key, packagist, ter):
    issues = []

    # Add new checks here
    if some_condition:
        issues.append("Description of issue")

    # Determine compliance level based on issues
    if critical_issue:
        return "critical", "; ".join(issues)
    # ...
```

## Resources

### scripts/
- `analyze_extensions.py`: Main analysis orchestration script
  - Discovers repositories via GitHub CLI
  - Extracts metadata from composer.json and ext_emconf.php
  - Checks publication status on Packagist and TER
  - Filters forked extensions (non-netresearch vendors)
  - Generates JSON dataset with compliance assessments

### references/
- `typo3_naming_standards.md`: TYPO3 community naming conventions
  - Extension key format (snake_case)
  - Composer package naming (kebab-case)
  - Git repository naming patterns
  - Compliance levels and criteria
  - Modern vs legacy extension patterns

- `netresearch_branding.md`: Netresearch branding guidelines
  - Color system (Turquoise, Orange, status colors)
  - Typography (Raleway, Open Sans)
  - Logo implementation (SVG)
  - Dashboard design patterns
  - Responsive breakpoints
  - Accessibility requirements

### assets/
- `dashboard_template.html`: Complete interactive dashboard template
  - Fully self-contained (embedded CSS and JavaScript)
  - Netresearch branding applied
  - Filtering, sorting, and search functionality
  - Tooltip explanations for statuses
  - Number formatting with k/M abbreviations
  - Responsive design for all screen sizes

## Troubleshooting

### GitHub API Authentication Errors
If `gh` CLI fails:
```bash
gh auth status
gh auth login
```

### CORS Errors with Local Files
If opening HTML with file:// protocol shows CORS errors:
- Solution 1: Serve via local HTTP server (`python3 -m http.server 8000`)
- Solution 2: Deploy to web server
- Cause: Browsers block file:// protocol fetch requests for security

### Missing Extensions in Analysis
If expected extensions don't appear:
- Check if repository names match TYPO3 patterns (contains "typo3", "t3x-", "context", etc.)
- Verify composer.json vendor is "netresearch" (forks are filtered out)
- Review script output for "Skipping fork" messages

### Incorrect Download Counts
If Packagist downloads seem wrong:
- Packagist API may have rate limits
- Downloads update periodically (not real-time)
- Re-run analysis after waiting a few minutes

## Technical Notes

### Dependencies
- GitHub CLI (`gh`) - Repository discovery and API access
- Python 3 - Script execution
- curl - API queries for Packagist and TER
- Modern web browser - Dashboard viewing

### Extension Key vs Composer-Only
Modern TYPO3 extensions (v11+) don't require `ext_emconf.php`:
- Extension key becomes optional
- All metadata in composer.json
- PSR-4 autoloading replaces TER dependency
- Extensions showing "Extension Key: N/A" are composer-only (not an error)

### Forked Extension Detection
Script automatically filters extensions where:
- composer.json "name" field has non-netresearch vendor
- Examples: mittwald/*, cpsit/*, visuellverstehen/*
- These are forked repositories maintained by other organizations
