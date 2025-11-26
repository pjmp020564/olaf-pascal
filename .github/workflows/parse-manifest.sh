#!/bin/bash

# Script to parse deployment-manifest.yml and create bundles accordingly
# This script uses yq (YAML processor) to parse the manifest file

set -e

MANIFEST_FILE="deployment-manifest.yml"
VERSION_TAG="$1"

if [ -z "$VERSION_TAG" ]; then
    echo "Usage: $0 <version_tag>"
    exit 1
fi

# Check if yq is available, if not install it
if ! command -v yq &> /dev/null; then
    echo "Installing yq..."
    sudo wget -qO /usr/local/bin/yq https://github.com/mikefarah/yq/releases/latest/download/yq_linux_amd64
    sudo chmod +x /usr/local/bin/yq
fi

echo "Parsing deployment manifest..."

# Function to filter competencies based on exposure criteria
filter_competencies() {
    local temp_dir="$1"
    local exposures="$2"  # Space-separated list like "export kernel"
    
    echo "Filtering competencies for exposure: $exposures"
    
    local collections_file="$temp_dir/.olaf/core/reference/competency-collections.json"
    if [ ! -f "$collections_file" ]; then
        echo "Warning: competency-collections.json not found"
        return
    fi
    
    # Build jq filter for exposure
    local exposure_filter=""
    for exposure in $exposures; do
        if [ -z "$exposure_filter" ]; then
            exposure_filter=".metadata.exposure == \"$exposure\""
        else
            exposure_filter="$exposure_filter or .metadata.exposure == \"$exposure\""
        fi
    done
    
    # Filter collections and save
    local temp_collections=$(mktemp)
    jq "[.[] | select($exposure_filter)]" "$collections_file" > "$temp_collections"
    mv "$temp_collections" "$collections_file"
}

# Function to filter skills based on status criteria
filter_skills() {
    local temp_dir="$1"
    local statuses="$2"  # Space-separated list like "proven mainstream"
    
    echo "Filtering skills for status: $statuses"
    
    # Build jq filter for status
    local status_filter=""
    for status in $statuses; do
        if [ -z "$status_filter" ]; then
            status_filter=".metadata.status == \"$status\""
        else
            status_filter="$status_filter or .metadata.status == \"$status\""
        fi
    done
    
    # Find and filter all skill manifest files
    find "$temp_dir/.olaf/data/competencies" -name "skill-manifest.json" 2>/dev/null | while read -r skill_file; do
        # Check if skill matches status filter
        local matches=$(jq "select($status_filter) | .metadata.id" "$skill_file" 2>/dev/null)
        
        if [ -z "$matches" ]; then
            # Skill doesn't match - remove its directory
            local skill_dir=$(dirname "$skill_file")
            echo "Removing skill: $(basename $skill_dir)"
            rm -rf "$skill_dir"
        fi
    done
}

# Function to create a filtered bundle
create_bundle() {
    local bundle_type="$1"
    local temp_dir="temp-${bundle_type}-bundle"
    
    echo "Creating ${bundle_type} bundles..."
    
    # Create temporary directory
    mkdir -p "$temp_dir"
    
    # Copy all common components
    echo "Copying all OLAF components..."
    yq eval '.common.directories[]' "$MANIFEST_FILE" | while read -r dir; do
        if [ -d "$dir" ]; then
            echo "Copying directory: $dir"
            cp -r "$dir" "$temp_dir/"
        fi
    done
    
    # Get filter criteria from manifest
    local competency_exposures=$(yq eval ".bundles.${bundle_type}.filters.competency_exposure[]" "$MANIFEST_FILE" | tr '\n' ' ')
    local skill_statuses=$(yq eval ".bundles.${bundle_type}.filters.skill_status[]" "$MANIFEST_FILE" | tr '\n' ' ')
    
    # Apply filters
    filter_competencies "$temp_dir" "$competency_exposures"
    filter_skills "$temp_dir" "$skill_statuses"
    
    # Create both zip and tar.gz bundles
    local bundle_name_zip="olaf-${bundle_type}.zip"
    local bundle_name_tgz="olaf-${bundle_type}.tar.gz"
    
    cd "$temp_dir"
    
    # Create zip bundle
    zip -r "../${bundle_name_zip}" .
    echo "Created: ${bundle_name_zip}"
    
    # Create tar.gz bundle
    tar -czf "../${bundle_name_tgz}" .
    echo "Created: ${bundle_name_tgz}"
    
    cd ..
    
    # Clean up
    rm -rf "$temp_dir"
}

# Function to generate distribution manifest with bundle metadata
generate_distribution_manifest() {
    local manifest_file="distribution-manifest.json"
    local timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    
    echo "Generating distribution manifest: $manifest_file"
    
    # Start JSON structure (matching OLAF Go command format)
    cat > "$manifest_file" << EOF
{
  "bundles": [
EOF
    
    # Process each bundle file
    local first=true
    for bundle in *.zip; do
        if [ -f "$bundle" ]; then
            # Add comma separator for all but first entry
            if [ "$first" = false ]; then
                echo "," >> "$manifest_file"
            fi
            first=false
            
            # Calculate SHA256 checksum
            local sha256=$(sha256sum "$bundle" | awk '{print $1}')
            
            # Write bundle entry to manifest (matching Go format: name, sha256, timestamp)
            cat >> "$manifest_file" << EOF
    {
      "name": "$bundle",
      "sha256": "$sha256",
      "timestamp": "$timestamp"
    }
EOF
        fi
    done
    
    # Close JSON structure
    cat >> "$manifest_file" << EOF

  ]
}
EOF
    
    echo "Distribution manifest created: $manifest_file"
    echo "Manifest contents:"
    cat "$manifest_file"
}

# Check if manifest exists
if [ ! -f "$MANIFEST_FILE" ]; then
    echo "Error: $MANIFEST_FILE not found!"
    exit 1
fi

echo "Creating bundles based on competency/skill filtering..."

# Create each bundle type
yq eval '.bundles | keys | .[]' "$MANIFEST_FILE" | while read -r bundle_type; do
    create_bundle "$bundle_type"
done

echo "Bundle creation completed!"

# Generate distribution manifest
echo "Generating distribution manifest..."
generate_distribution_manifest
