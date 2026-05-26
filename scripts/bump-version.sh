#!/bin/bash
# bump-version.sh - Increment Git-Core Protocol version
# Usage: ./scripts/bump-version.sh [major|minor|patch]

set -e

VERSION_FILE=".git-core-protocol-version"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

# Get current version
if [ ! -f "$VERSION_FILE" ]; then
    echo "1.0.0" > "$VERSION_FILE"
fi

CURRENT=$(cat "$VERSION_FILE" | tr -d '[:space:]')
IFS='.' read -r MAJOR MINOR PATCH <<< "$CURRENT"

# Default to patch
BUMP_TYPE="${1:-patch}"

case "$BUMP_TYPE" in
    major)
        MAJOR=$((MAJOR + 1))
        MINOR=0
        PATCH=0
        ;;
    minor)
        MINOR=$((MINOR + 1))
        PATCH=0
        ;;
    patch)
        PATCH=$((PATCH + 1))
        ;;
    *)
        echo -e "${RED}❌ Invalid bump type: $BUMP_TYPE${NC}"
        echo "Usage: $0 [major|minor|patch]"
        exit 1
        ;;
esac

NEW_VERSION="$MAJOR.$MINOR.$PATCH"

# Update version file
echo "$NEW_VERSION" > "$VERSION_FILE"

echo -e "${CYAN}🔄 Version Bumped${NC}"
echo -e "   ${YELLOW}$CURRENT${NC} → ${GREEN}$NEW_VERSION${NC}"
echo ""

# Update VERSION file
echo -n "$NEW_VERSION" > "VERSION"
echo -e "${GREEN}✓ Updated VERSION${NC}"

# Update package.json
if [ -f "package.json" ]; then
    sed -i "s/\"version\": \"[^\"]*\"/\"version\": \"$NEW_VERSION\"/" package.json 2>/dev/null || \
    sed -i '' "s/\"version\": \"[^\"]*\"/\"version\": \"$NEW_VERSION\"/" package.json
    echo -e "${GREEN}✓ Updated package.json${NC}"
fi

# Update AGENTS.md version reference
if [ -f "AGENTS.md" ]; then
    sed -i "s/Protocol Version: .*/Protocol Version: $NEW_VERSION/" AGENTS.md 2>/dev/null || \
    sed -i '' "s/Protocol Version: .*/Protocol Version: $NEW_VERSION/" AGENTS.md
    sed -i "s/protocol_version: .*/protocol_version: $NEW_VERSION/" AGENTS.md 2>/dev/null || \
    sed -i '' "s/protocol_version: .*/protocol_version: $NEW_VERSION/" AGENTS.md
    sed -i 's/tags: \["#gitcore", "#protocol", "#v[^"]*", "#minimal"\]/tags: \["#gitcore", "#protocol", "#v'"$NEW_VERSION"'", "#minimal"\]/' AGENTS.md 2>/dev/null || \
    sed -i '' 's/tags: \["#gitcore", "#protocol", "#v[^"]*", "#minimal"\]/tags: \["#gitcore", "#protocol", "#v'"$NEW_VERSION"'", "#minimal"\]/' AGENTS.md
    echo -e "${GREEN}✓ Updated AGENTS.md${NC}"
fi

# Update README.md version reference
if [ -f "README.md" ]; then
    sed -i "s/protocol_version: .*/protocol_version: $NEW_VERSION/" README.md 2>/dev/null || \
    sed -i '' "s/protocol_version: .*/protocol_version: $NEW_VERSION/" README.md
    
    sed -i "s/Git-Core Protocol v.*/Git-Core Protocol v$NEW_VERSION/" README.md 2>/dev/null || \
    sed -i '' "s/Git-Core Protocol v.*/Git-Core Protocol v$NEW_VERSION/" README.md
    
    sed -i "s/\*\*Protocol Version: .*\*\*/\*\*Protocol Version: $NEW_VERSION\*\*/" README.md 2>/dev/null || \
    sed -i '' "s/\*\*Protocol Version: .*\*\*/\*\*Protocol Version: $NEW_VERSION\*\*/" README.md
    
    sed -i "s/\*Git-Core Protocol — SWAL Pipeline — v.*/\*Git-Core Protocol — SWAL Pipeline — v$NEW_VERSION\*/" README.md 2>/dev/null || \
    sed -i '' "s/\*Git-Core Protocol — SWAL Pipeline — v.*/\*Git-Core Protocol — SWAL Pipeline — v$NEW_VERSION\*/" README.md
    
    echo -e "${GREEN}✓ Updated README.md${NC}"
fi

# Update features.json
if [ -f ".gitcore/features.json" ]; then
    sed -i "s/\"protocol_version\": \"[^\"]*\"/\"protocol_version\": \"$NEW_VERSION\"/" .gitcore/features.json 2>/dev/null || \
    sed -i '' "s/\"protocol_version\": \"[^\"]*\"/\"protocol_version\": \"$NEW_VERSION\"/" .gitcore/features.json
    sed -i "s/Version [0-9.]* enforced/Version $NEW_VERSION enforced/" .gitcore/features.json 2>/dev/null || \
    sed -i '' "s/Version [0-9.]* enforced/Version $NEW_VERSION enforced/" .gitcore/features.json
    echo -e "${GREEN}✓ Updated features.json${NC}"
fi

# Update AGENT_INDEX.md
if [ -f ".gitcore/AGENT_INDEX.md" ]; then
    sed -i "s/protocol_version: .*/protocol_version: $NEW_VERSION/" .gitcore/AGENT_INDEX.md 2>/dev/null || \
    sed -i '' "s/protocol_version: .*/protocol_version: $NEW_VERSION/" .gitcore/AGENT_INDEX.md
    echo -e "${GREEN}✓ Updated AGENT_INDEX.md${NC}"
fi

# Run tests
echo -e "${CYAN}🧪 Running validation tests...${NC}"
if [ -f "./scripts/test-integration.sh" ]; then
    bash ./scripts/test-integration.sh
fi
if [ -f "./scripts/test-adaptive-system.sh" ]; then
    bash ./scripts/test-adaptive-system.sh
fi

# Show git commands to commit
echo ""
echo -e "${YELLOW}📋 To commit this version bump:${NC}"
echo "   git add VERSION $VERSION_FILE package.json AGENTS.md README.md .gitcore/features.json .gitcore/AGENT_INDEX.md"
echo "   git commit -m \"chore: bump version to v$NEW_VERSION\""
echo "   git tag -a v$NEW_VERSION -m \"Release v$NEW_VERSION\""
echo "   git push origin main --tags"
