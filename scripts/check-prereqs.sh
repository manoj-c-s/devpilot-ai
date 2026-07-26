#!/usr/bin/env bash

# DevPilot AI - Local Environment Validation Script

BOLD='\033[1m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BOLD}Checking DevPilot AI Prerequisites...${NC}\n"

check_command() {
    local cmd=$1
    local name=$2
    if command -v "$cmd" &> /dev/null; then
        echo -e "  [${GREEN}✓${NC}] $name is installed: ($($cmd --version 2>&1 | head -n 1))"
        return 0
    else
        echo -e "  [${RED}✗${NC}] $name is NOT installed or not in PATH."
        return 1
    fi
}

ERRORS=0

check_command git "Git" || ERRORS=$((ERRORS+1))
check_command docker "Docker Engine" || ERRORS=$((ERRORS+1))
check_command "docker compose" "Docker Compose" || check_command docker-compose "Docker Compose" || ERRORS=$((ERRORS+1))
check_command python3 "Python 3" || ERRORS=$((ERRORS+1))
check_command node "Node.js" || ERRORS=$((ERRORS+1))
check_command ng "Angular CLI" || ERRORS=$((ERRORS+1))
check_command psql "PostgreSQL Client (psql)" || ERRORS=$((ERRORS+1))
check_command redis-cli "Redis Client" || ERRORS=$((ERRORS+1))

echo ""
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}${BOLD}SUCCESS: All local prerequisites are satisfied! Your environment is ready.${NC}"
    exit 0
else
    echo -e "${RED}${BOLD}FAILURE: $ERRORS prerequisite(s) missing. Please install missing tools above.${NC}"
    exit 1
fi
