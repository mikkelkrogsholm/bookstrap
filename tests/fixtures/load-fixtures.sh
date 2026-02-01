#!/bin/bash
# load-fixtures.sh - Load test fixtures into SurrealDB for testing

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DB_HOST="${SURREAL_HOST:-127.0.0.1:2665}"
DB_NAMESPACE="${SURREAL_NAMESPACE:-test}"
DB_DATABASE="${SURREAL_DATABASE:-bookstrap_test}"
DB_USER="${SURREAL_USER:-root}"
DB_PASS="${SURREAL_PASS:-root}"

FIXTURES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${BLUE}→ Loading Bookstrap test fixtures${NC}"
echo "Database: ${DB_HOST}/${DB_NAMESPACE}/${DB_DATABASE}"

# Check if SurrealDB is running
if ! curl -s "http://${DB_HOST}/health" > /dev/null 2>&1; then
    echo -e "${RED}Error: SurrealDB is not running at ${DB_HOST}${NC}"
    echo "Start SurrealDB first: ./start-surreal.sh"
    exit 1
fi

echo -e "${GREEN}✓ SurrealDB is running${NC}"

# Function to execute SurrealQL
execute_surql() {
    local query="$1"
    curl -s -X POST \
        -H "Content-Type: application/json" \
        -H "Accept: application/json" \
        -u "${DB_USER}:${DB_PASS}" \
        -d "${query}" \
        "http://${DB_HOST}/sql" \
        --header "NS: ${DB_NAMESPACE}" \
        --header "DB: ${DB_DATABASE}"
}

# Initialize schema first (assuming schema is at schema/bookstrap.surql)
SCHEMA_FILE="$(dirname "$FIXTURES_DIR")/../schema/bookstrap.surql"
if [ -f "$SCHEMA_FILE" ]; then
    echo -e "${BLUE}→ Loading database schema${NC}"
    # Read and execute schema file
    surreal sql \
        --conn "http://${DB_HOST}" \
        --user "${DB_USER}" \
        --pass "${DB_PASS}" \
        --ns "${DB_NAMESPACE}" \
        --db "${DB_DATABASE}" \
        --file "${SCHEMA_FILE}" > /dev/null 2>&1
    echo -e "${GREEN}✓ Schema loaded${NC}"
else
    echo -e "${YELLOW}Warning: Schema file not found at ${SCHEMA_FILE}${NC}"
fi

# Clear existing test data
echo -e "${BLUE}→ Clearing existing test data${NC}"
execute_surql "DELETE source; DELETE character; DELETE location; DELETE event; DELETE concept; DELETE knowledge_gap; DELETE section; DELETE brd_section;" > /dev/null
echo -e "${GREEN}✓ Test data cleared${NC}"

# Load sources from JSON fixture
echo -e "${BLUE}→ Loading sample sources${NC}"
SOURCES_JSON="${FIXTURES_DIR}/sample-sources.json"
if [ -f "$SOURCES_JSON" ]; then
    # Parse JSON and create source records
    python3 << EOF
import json
import sys
import requests

with open('${SOURCES_JSON}', 'r') as f:
    sources = json.load(f)

for source in sources:
    # Build CREATE statement
    query = f"""
    CREATE {source['id']} SET
        title = {json.dumps(source['title'])},
        url = {json.dumps(source['url'])},
        author = {json.dumps(source.get('author', ''))},
        publication = {json.dumps(source.get('publication', ''))},
        published_date = {json.dumps(source.get('published_date', ''))},
        source_type = {json.dumps(source['source_type'])},
        reliability = {json.dumps(source['reliability'])},
        reliability_score = {source['reliability_score']},
        content = {json.dumps(source['content'])},
        embedding = {json.dumps(source.get('embedding', []))},
        ingested_at = time::now();
    """

    # Execute query
    response = requests.post(
        'http://${DB_HOST}/sql',
        headers={
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'NS': '${DB_NAMESPACE}',
            'DB': '${DB_DATABASE}'
        },
        auth=('${DB_USER}', '${DB_PASS}'),
        data=query
    )

    if response.status_code != 200:
        print(f"Error loading source {source['id']}: {response.text}", file=sys.stderr)
        sys.exit(1)

print(f"Loaded {len(sources)} sources")
EOF
    echo -e "${GREEN}✓ Sample sources loaded${NC}"
else
    echo -e "${YELLOW}Warning: sample-sources.json not found${NC}"
fi

# Load entities from JSON fixture
echo -e "${BLUE}→ Loading sample entities${NC}"
ENTITIES_JSON="${FIXTURES_DIR}/sample-entities.json"
if [ -f "$ENTITIES_JSON" ]; then
    python3 << EOF
import json
import sys
import requests

with open('${ENTITIES_JSON}', 'r') as f:
    data = json.load(f)

# Load characters
for char in data.get('characters', []):
    query = f"""
    CREATE {char['id']} SET
        name = {json.dumps(char['name'])},
        description = {json.dumps(char['description'])},
        status = {json.dumps(char.get('status', 'unknown'))},
        embedding = {json.dumps(char.get('embedding', []))};
    """
    response = requests.post(
        'http://${DB_HOST}/sql',
        headers={'Content-Type': 'application/json', 'NS': '${DB_NAMESPACE}', 'DB': '${DB_DATABASE}'},
        auth=('${DB_USER}', '${DB_PASS}'),
        data=query
    )
    if response.status_code != 200:
        print(f"Error loading character {char['id']}", file=sys.stderr)

print(f"Loaded {len(data.get('characters', []))} characters")

# Load locations
for loc in data.get('locations', []):
    query = f"""
    CREATE {loc['id']} SET
        name = {json.dumps(loc['name'])},
        description = {json.dumps(loc['description'])},
        introduced = {str(loc.get('introduced', False)).lower()},
        embedding = {json.dumps(loc.get('embedding', []))};
    """
    response = requests.post(
        'http://${DB_HOST}/sql',
        headers={'Content-Type': 'application/json', 'NS': '${DB_NAMESPACE}', 'DB': '${DB_DATABASE}'},
        auth=('${DB_USER}', '${DB_PASS}'),
        data=query
    )
    if response.status_code != 200:
        print(f"Error loading location {loc['id']}", file=sys.stderr)

print(f"Loaded {len(data.get('locations', []))} locations")

# Load events
for event in data.get('events', []):
    date_val = f"<datetime>{json.dumps(event.get('date', ''))}" if event.get('date') else 'NONE'
    query = f"""
    CREATE {event['id']} SET
        name = {json.dumps(event['name'])},
        description = {json.dumps(event['description'])},
        date = {date_val},
        sequence = {event.get('sequence', 0)},
        embedding = {json.dumps(event.get('embedding', []))};
    """
    response = requests.post(
        'http://${DB_HOST}/sql',
        headers={'Content-Type': 'application/json', 'NS': '${DB_NAMESPACE}', 'DB': '${DB_DATABASE}'},
        auth=('${DB_USER}', '${DB_PASS}'),
        data=query
    )
    if response.status_code != 200:
        print(f"Error loading event {event['id']}", file=sys.stderr)

print(f"Loaded {len(data.get('events', []))} events")

# Load concepts
for concept in data.get('concepts', []):
    query = f"""
    CREATE {concept['id']} SET
        name = {json.dumps(concept['name'])},
        description = {json.dumps(concept['description'])},
        embedding = {json.dumps(concept.get('embedding', []))};
    """
    response = requests.post(
        'http://${DB_HOST}/sql',
        headers={'Content-Type': 'application/json', 'NS': '${DB_NAMESPACE}', 'DB': '${DB_DATABASE}'},
        auth=('${DB_USER}', '${DB_PASS}'),
        data=query
    )
    if response.status_code != 200:
        print(f"Error loading concept {concept['id']}", file=sys.stderr)

print(f"Loaded {len(data.get('concepts', []))} concepts")

# Load knowledge gaps
for gap in data.get('knowledge_gaps', []):
    query = f"""
    CREATE {gap['id']} SET
        question = {json.dumps(gap['question'])},
        context = {json.dumps(gap['context'])},
        priority = {json.dumps(gap['priority'])},
        category = {json.dumps(gap.get('category', ''))},
        resolved = {str(gap.get('resolved', False)).lower()},
        created_at = <datetime>{json.dumps(gap.get('created_at', ''))};
    """
    response = requests.post(
        'http://${DB_HOST}/sql',
        headers={'Content-Type': 'application/json', 'NS': '${DB_NAMESPACE}', 'DB': '${DB_DATABASE}'},
        auth=('${DB_USER}', '${DB_PASS}'),
        data=query
    )
    if response.status_code != 200:
        print(f"Error loading knowledge gap {gap['id']}", file=sys.stderr)

print(f"Loaded {len(data.get('knowledge_gaps', []))} knowledge gaps")
EOF
    echo -e "${GREEN}✓ Sample entities loaded${NC}"
else
    echo -e "${YELLOW}Warning: sample-entities.json not found${NC}"
fi

# Create sample relationships
echo -e "${BLUE}→ Creating sample relationships${NC}"
execute_surql "
RELATE source:soe_manual->supports->concept:wireless_operator_tradecraft;
RELATE source:soe_manual->supports->concept:type_b_radio;
RELATE source:lyon_resistance->supports->concept:resistance_network;
RELATE source:gestapo_methods->supports->concept:direction_finding;
RELATE source:virginia_hall->supports->character:virginia_hall;

RELATE event:recruitment->precedes->event:beaulieu_training;
RELATE event:beaulieu_training->precedes->event:deployment;
RELATE event:deployment->precedes->event:first_transmission;
RELATE event:first_transmission->precedes->event:network_compromise;

RELATE character:anna_moreau->knows->character:henri_dubois;
RELATE character:anna_moreau->knows->character:virginia_hall;
" > /dev/null
echo -e "${GREEN}✓ Sample relationships created${NC}"

# Summary
echo ""
echo -e "${GREEN}✓ Test fixtures loaded successfully${NC}"
echo ""
echo "Summary:"
execute_surql "SELECT count() FROM source; SELECT count() FROM character; SELECT count() FROM location; SELECT count() FROM event; SELECT count() FROM concept; SELECT count() FROM knowledge_gap;" | python3 -m json.tool 2>/dev/null || echo "Use 'surreal sql' to query the database"

echo ""
echo -e "${BLUE}Test database ready at:${NC} ${DB_HOST}/${DB_NAMESPACE}/${DB_DATABASE}"
echo -e "${BLUE}Run tests with:${NC} pytest tests/"
