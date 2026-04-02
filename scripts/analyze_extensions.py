#!/usr/bin/env python3
"""
TYPO3 Extension Analyzer - Comprehensive Version
Proper compliance priorities, Netresearch conventions, full documentation checks
"""

import json
import subprocess
import sys
import re
from typing import Dict, List, Optional, Tuple

def get_github_repos(org: str = "netresearch") -> List[str]:
    """Discover all repositories"""
    try:
        result = subprocess.run(
            ["gh", "repo", "list", org, "--limit", "1000", "--json", "name"],
            capture_output=True,
            text=True,
            check=True
        )
        repos = json.loads(result.stdout)
        return [repo["name"] for repo in repos]
    except subprocess.CalledProcessError as e:
        print(f"Error fetching repos: {e.stderr}", file=sys.stderr)
        return []

def fetch_file_content(org: str, repo: str, filepath: str) -> Optional[str]:
    """Fetch file content from GitHub repository"""
    try:
        result = subprocess.run(
            ["gh", "api", f"/repos/{org}/{repo}/contents/{filepath}"],
            capture_output=True,
            text=True,
            check=True
        )
        data = json.loads(result.stdout)
        import base64
        return base64.b64decode(data["content"]).decode("utf-8")
    except:
        return None

def extract_composer_data(content: str) -> Tuple[Optional[str], Optional[str]]:
    """Extract composer package name and extension key"""
    try:
        data = json.loads(content)
        composer_name = data.get("name")

        # Check for extension key in extra.typo3/cms
        ext_key = None
        if "extra" in data:
            typo3_config = data["extra"].get("typo3/cms", {})
            if isinstance(typo3_config, dict):
                ext_key = typo3_config.get("extension-key")

            if not ext_key:
                typo3_extra = data["extra"].get("typo3", {})
                if isinstance(typo3_extra, dict):
                    ext_key = typo3_extra.get("extension-key")

        return composer_name, ext_key
    except:
        return None, None

def extract_ext_key_from_emconf(content: str) -> Optional[str]:
    """Extract extension key from ext_emconf.php"""
    match = re.search(r"\$EM_CONF\['([^']+)'\]", content)
    if match:
        return match.group(1)
    return None

def check_packagist(composer_name: str) -> Dict:
    """Check Packagist publication, downloads, and ownership"""
    try:
        result = subprocess.run(
            ["curl", "-s", f"https://repo.packagist.org/p2/{composer_name}.json"],
            capture_output=True,
            text=True,
            check=True
        )
        data = json.loads(result.stdout)

        if "packages" in data and composer_name in data["packages"]:
            downloads_result = subprocess.run(
                ["curl", "-s", f"https://packagist.org/packages/{composer_name}/stats.json"],
                capture_output=True,
                text=True,
                check=True
            )
            downloads_data = json.loads(downloads_result.stdout)
            total = downloads_data.get("downloads", {}).get("total", 0)

            is_netresearch = composer_name.startswith("netresearch/")

            return {
                "published": True,
                "downloads": total,
                "netresearch_control": is_netresearch,
                "url": f"https://packagist.org/packages/{composer_name}"
            }
        return {
            "published": False,
            "downloads": 0,
            "netresearch_control": False,
            "url": f"https://packagist.org/packages/{composer_name}"
        }
    except:
        return {
            "published": False,
            "downloads": 0,
            "netresearch_control": False,
            "url": f"https://packagist.org/packages/{composer_name}"
        }

def check_ter(ext_key: str) -> Dict:
    """Check TER publication and ownership"""
    try:
        result = subprocess.run(
            ["curl", "-s", "-L", f"https://extensions.typo3.org/extension/{ext_key}"],
            capture_output=True,
            text=True,
            check=True
        )
        content = result.stdout

        # Check if extension exists (more robust detection)
        is_404 = ("Page not found" in content or
                  "extension not found" in content.lower() or
                  "404" in content[:500])

        has_extension_page = f"<title>TYPO3 Extension" in content

        if is_404 or not has_extension_page:
            return {
                "published": False,
                "netresearch_control": False,
                "url": f"https://extensions.typo3.org/extension/{ext_key}"
            }

        # Extension exists - check ownership
        is_netresearch = "netresearch" in content.lower()

        return {
            "published": True,
            "netresearch_control": is_netresearch,
            "url": f"https://extensions.typo3.org/extension/{ext_key}"
        }
    except:
        return {
            "published": False,
            "netresearch_control": False,
            "url": f"https://extensions.typo3.org/extension/{ext_key}"
        }

def check_docs(composer_name: str) -> Dict:
    """Check if documentation exists on docs.typo3.org"""
    if not composer_name or composer_name == "N/A":
        return {"exists": False, "url": ""}

    try:
        # docs.typo3.org/p/vendor/package/main/en-us/
        # Note: docs.typo3.org blocks HEAD requests, need GET
        url = f"https://docs.typo3.org/p/{composer_name}/main/en-us/"
        result = subprocess.run(
            ["curl", "-s", url],
            capture_output=True,
            text=True,
            check=True
        )

        # Check if page exists (not 404)
        has_docs = "Page not found (404)" not in result.stdout and len(result.stdout) > 1000

        return {
            "exists": has_docs,
            "url": url
        }
    except:
        return {
            "exists": False,
            "url": f"https://docs.typo3.org/p/{composer_name}/main/en-us/"
        }

def check_netresearch_convention(repo_name: str, composer_name: Optional[str], ext_key: str) -> Dict:
    """
    Check if extension follows Netresearch naming convention:
    - Repo: t3x-nr-something (with nr- prefix for Netresearch)
    - Composer: netresearch/something or netresearch/nr-something
    - Ext key: nr_something (with nr_ prefix)

    Some legacy extensions like "contexts" may not follow this (predates convention)
    """
    issues = []

    # Check repo name
    has_nr_prefix_repo = repo_name.startswith("t3x-nr-") or repo_name.startswith("t3x-nr_")
    if not has_nr_prefix_repo and repo_name.startswith("t3x-"):
        issues.append(f"Repo name '{repo_name}' lacks 'nr-' prefix (Netresearch convention)")

    # Check composer package name
    if composer_name and composer_name.startswith("netresearch/"):
        package = composer_name.split('/')[-1]
        has_nr_prefix_composer = package.startswith("nr-") or package.startswith("nr_")
        if not has_nr_prefix_composer:
            issues.append(f"Composer package '{package}' lacks 'nr-' prefix (Netresearch convention)")

    # Check extension key
    has_nr_prefix_extkey = ext_key.startswith("nr_")
    if not has_nr_prefix_extkey:
        issues.append(f"Extension key '{ext_key}' lacks 'nr_' prefix (Netresearch convention)")

    follows_convention = len(issues) == 0

    return {
        "follows_convention": follows_convention,
        "issues": issues,
        "note": "Legacy extensions may predate this convention" if not follows_convention else None
    }

def assess_naming_compliance(name: str, name_type: str) -> Tuple[str, str]:
    """
    Assess naming compliance - returns (status, explanation)
    Checks BOTH format conventions AND Netresearch conventions (nr_ prefix)
    """
    if name_type == "repo":
        has_hyphen = "-" in name
        has_underscore = "_" in name

        # Format violations
        if has_hyphen and has_underscore:
            return "warning", "Mixed separators (hyphens and underscores)"
        elif has_underscore:
            return "info", "Uses underscores (hyphens preferred for git repos)"

        # Format correct (kebab-case), check Netresearch convention
        if name.startswith("t3x-nr-") or name.startswith("nr-"):
            return "compliant", "Follows kebab-case and Netresearch convention"
        else:
            return "info", "Follows kebab-case but lacks 'nr-' prefix (legacy)"

    elif name_type == "composer":
        package = name.split('/')[-1]

        # Format violations
        if "_" in package:
            return "info", "Uses underscores (hyphens required for composer)"

        # Format correct (kebab-case), check Netresearch convention
        if package.startswith("nr-"):
            return "compliant", "Follows kebab-case and Netresearch convention"
        else:
            return "info", "Follows kebab-case but lacks 'nr-' prefix (legacy)"

    elif name_type == "ext_key":
        # Format violations
        if "-" in name:
            return "info", "Uses hyphens (underscores required for ext keys)"

        # Format correct (snake_case), check Netresearch convention
        if name.startswith("nr_"):
            return "compliant", "Follows snake_case and Netresearch convention"
        else:
            return "info", "Follows snake_case but lacks 'nr_' prefix (legacy)"

    return "compliant", ""

def assess_overall_compliance(repo_name: str, composer_name: Optional[str], ext_key: str,
                             packagist: Dict, ter: Dict, docs: Dict,
                             netresearch_conv: Dict,
                             repo_status: str) -> Tuple[str, str, List[str]]:
    """
    Assess overall compliance with PROPER priorities:
    - CRITICAL: Missing publication (should be on Packagist/TER but isn't)
    - WARNING: Naming issues (mixed separators, wrong conventions)
    - INFO: Minor issues
    """
    critical_issues = []
    warnings = []
    info = []

    # CRITICAL: Missing publication
    if composer_name and composer_name != "N/A":
        if not packagist["published"]:
            critical_issues.append("Has composer.json but NOT published on Packagist")

    # CRITICAL: Not on TER (most TYPO3 extensions should be)
    if not ter["published"]:
        critical_issues.append("NOT published on TER (TYPO3 Extension Repository)")

    # WARNING: Mixed separators in repo name
    if repo_status == "warning":
        warnings.append("Git repo name mixes hyphens and underscores")

    # WARNING: Not following Netresearch conventions
    if not netresearch_conv["follows_convention"]:
        warnings.append("Does not follow Netresearch naming convention (nr_ prefix)")

    # INFO: Minor naming issues
    if repo_status == "info":
        info.append("Git repo uses underscores (hyphens preferred)")

    # INFO: No documentation
    if not docs["exists"]:
        info.append("No documentation on docs.typo3.org")

    # Determine overall compliance level
    if critical_issues:
        return "critical", "; ".join(critical_issues), critical_issues + warnings + info
    elif warnings:
        return "warning", "; ".join(warnings), warnings + info
    elif info:
        return "info", "; ".join(info), info
    else:
        return "compliant", "Fully compliant: published, documented, follows conventions", []

def get_github_community_metrics(org: str, repo_name: str) -> Dict:
    """Get GitHub community engagement metrics"""
    try:
        # Get basic metrics
        result = subprocess.run(
            ["gh", "repo", "view", f"{org}/{repo_name}", "--json",
             "stargazerCount,forkCount,watchers,issues"],
            capture_output=True,
            text=True,
            check=True
        )
        data = json.loads(result.stdout)

        # Extract counts
        watchers_count = data.get("watchers", {}).get("totalCount", 0) if isinstance(data.get("watchers"), dict) else 0
        issues_count = data.get("issues", {}).get("totalCount", 0) if isinstance(data.get("issues"), dict) else 0

        return {
            "stars": data.get("stargazerCount", 0),
            "forks": data.get("forkCount", 0),
            "watchers": watchers_count,
            "open_issues": issues_count,
        }
    except Exception as e:
        # Silent fail - return zeros
        return {
            "stars": 0,
            "forks": 0,
            "watchers": 0,
            "open_issues": 0
        }

def analyze_extension(org: str, repo_name: str) -> Optional[Dict]:
    """Analyze a single TYPO3 extension repository"""
    print(f"Analyzing {repo_name}...", file=sys.stderr)

    # Fetch composer.json
    composer_content = fetch_file_content(org, repo_name, "composer.json")
    if not composer_content:
        print(f"  → No composer.json, skipping", file=sys.stderr)
        return None

    composer_name, ext_key_composer = extract_composer_data(composer_content)

    # Skip forked extensions
    if composer_name and not composer_name.startswith("netresearch/"):
        print(f"  → Fork: {composer_name}, skipping", file=sys.stderr)
        return None

    # Fetch ext_emconf.php
    emconf_content = fetch_file_content(org, repo_name, "ext_emconf.php")
    ext_key_emconf = extract_ext_key_from_emconf(emconf_content) if emconf_content else None

    # Extension key MUST be defined
    ext_key = None
    ext_key_source = None
    ext_key_mismatch = False

    if ext_key_emconf and ext_key_composer:
        if ext_key_emconf == ext_key_composer:
            ext_key = ext_key_emconf
            ext_key_source = "ext_emconf.php and composer.json (matching)"
        else:
            ext_key_mismatch = True
            ext_key = ext_key_emconf
            ext_key_source = f"MISMATCH: emconf='{ext_key_emconf}' vs composer='{ext_key_composer}'"
    elif ext_key_emconf:
        ext_key = ext_key_emconf
        ext_key_source = "ext_emconf.php"
    elif ext_key_composer:
        ext_key = ext_key_composer
        ext_key_source = "composer.json extra.typo3/cms.extension-key"
    else:
        print(f"  → No extension key (not a TYPO3 extension), skipping", file=sys.stderr)
        return None

    # Check all platforms
    packagist = check_packagist(composer_name) if composer_name else {
        "published": False, "downloads": 0, "netresearch_control": False, "url": ""
    }
    ter = check_ter(ext_key)
    docs = check_docs(composer_name)

    # Get GitHub community metrics
    community_metrics = get_github_community_metrics(org, repo_name)

    # Check Netresearch naming convention
    netresearch_conv = check_netresearch_convention(repo_name, composer_name, ext_key)

    # Assess naming compliance
    repo_status, repo_explanation = assess_naming_compliance(repo_name, "repo")
    composer_status, composer_explanation = assess_naming_compliance(
        composer_name if composer_name else "", "composer"
    )
    ext_key_status, ext_key_explanation = assess_naming_compliance(ext_key, "ext_key")

    # Overall compliance with PROPER priorities
    if ext_key_mismatch:
        compliance = "critical"
        detail = f"Extension key MISMATCH: ext_emconf='{ext_key_emconf}' vs composer='{ext_key_composer}'"
        all_issues = [detail]
    else:
        compliance, detail, all_issues = assess_overall_compliance(
            repo_name, composer_name, ext_key, packagist, ter, docs,
            netresearch_conv, repo_status
        )

    # Build result
    result = {
        "repo_name": repo_name,
        "git_url": f"https://github.com/{org}/{repo_name}",
        "repo_naming": {
            "status": repo_status,
            "explanation": repo_explanation
        },
        "composer_name": composer_name or "N/A",
        "composer_naming": {
            "status": composer_status if composer_name else "n/a",
            "explanation": composer_explanation if composer_name else "No composer.json"
        },
        "ext_key": ext_key,
        "ext_key_source": ext_key_source,
        "ext_key_mismatch": ext_key_mismatch,
        "ext_key_naming": {
            "status": ext_key_status,
            "explanation": ext_key_explanation
        },
        "netresearch_convention": netresearch_conv,
        "compliance": compliance,
        "compliance_detail": detail,
        "all_issues": all_issues,
        "publication": {
            "packagist": packagist,
            "ter": ter,
            "docs": docs
        },
        "community": community_metrics
    }

    return result

def main():
    """Main analysis workflow"""
    import argparse
    parser = argparse.ArgumentParser(description="Comprehensive TYPO3 extension analysis")
    parser.add_argument("--org", default="netresearch", help="GitHub organization")
    parser.add_argument("--output", default="extensions_analysis.json", help="Output JSON file")
    args = parser.parse_args()

    print(f"🔍 Discovering repos in {args.org}...", file=sys.stderr)
    repos = get_github_repos(args.org)
    print(f"📦 Found {len(repos)} repositories", file=sys.stderr)

    extensions = []
    for repo in repos:
        result = analyze_extension(args.org, repo)
        if result:
            extensions.append(result)

    # Statistics
    total_downloads = sum(ext["publication"]["packagist"]["downloads"] for ext in extensions)
    published_packagist = sum(1 for ext in extensions if ext["publication"]["packagist"]["published"])
    published_ter = sum(1 for ext in extensions if ext["publication"]["ter"]["published"])
    packagist_netresearch = sum(1 for ext in extensions if ext["publication"]["packagist"].get("netresearch_control", False))
    ter_netresearch = sum(1 for ext in extensions if ext["publication"]["ter"].get("netresearch_control", False))
    has_docs = sum(1 for ext in extensions if ext["publication"]["docs"]["exists"])
    ext_key_mismatches = sum(1 for ext in extensions if ext.get("ext_key_mismatch", False))
    follows_convention = sum(1 for ext in extensions if ext["netresearch_convention"]["follows_convention"])

    critical = sum(1 for ext in extensions if ext["compliance"] == "critical")
    warning = sum(1 for ext in extensions if ext["compliance"] == "warning")

    # Output
    output = {
        "meta": {
            "generated": subprocess.run(["date", "-Iseconds"], capture_output=True, text=True).stdout.strip(),
            "organization": args.org,
            "version": "4.0-comprehensive",
            "rules": {
                "extension_key": "Must be defined in ext_emconf.php OR composer.json extra - NO guessing",
                "compliance_priority": "CRITICAL=missing publication, WARNING=naming issues, INFO=minor issues",
                "netresearch_convention": "t3x-nr-* / netresearch/nr-* / nr_* prefix expected"
            }
        },
        "statistics": {
            "total_extensions": len(extensions),
            "compliance": {
                "critical": critical,
                "warning": warning,
                "compliant": len(extensions) - critical - warning
            },
            "publication": {
                "packagist": published_packagist,
                "packagist_netresearch": packagist_netresearch,
                "ter": published_ter,
                "ter_netresearch": ter_netresearch,
                "has_docs": has_docs
            },
            "quality": {
                "ext_key_mismatches": ext_key_mismatches,
                "follows_netresearch_convention": follows_convention,
                "total_downloads": total_downloads
            }
        },
        "extensions": extensions
    }

    with open(args.output, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\n✅ Analysis complete! Results: {args.output}", file=sys.stderr)
    print(f"📊 Extensions: {len(extensions)}", file=sys.stderr)
    print(f"🔴 Critical: {critical} | ⚠️  Warning: {warning} | ✅ Compliant: {len(extensions) - critical - warning}", file=sys.stderr)
    print(f"📦 Packagist: {published_packagist}/{len(extensions)} ({packagist_netresearch} Netresearch)", file=sys.stderr)
    print(f"📦 TER: {published_ter}/{len(extensions)} ({ter_netresearch} Netresearch)", file=sys.stderr)
    print(f"📚 Docs: {has_docs}/{len(extensions)}", file=sys.stderr)
    print(f"🏷️  Netresearch Convention: {follows_convention}/{len(extensions)}", file=sys.stderr)
    print(f"💾 Downloads: {total_downloads:,}", file=sys.stderr)

if __name__ == "__main__":
    main()
