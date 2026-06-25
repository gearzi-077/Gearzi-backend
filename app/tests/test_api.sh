#!/bin/bash

BASE_URL="http://127.0.0.1:8000"

echo "======================================="
echo "GEARZI LOGIN TEST"
echo "======================================="

RESPONSE=$(curl -s -X POST "$BASE_URL/auth/login" -H "Content-Type: application/json" -d '{"email":"[admin@gearzi.com](mailto:admin@gearzi.com)","password":"Admin123!"}')

echo ""
echo "Login Response:"
echo "$RESPONSE"

TOKEN=$(echo "$RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

echo ""
echo "Access Token:"
echo "$TOKEN"

echo ""
echo "Testing /auth/me"

curl -s -H "Authorization: Bearer $TOKEN" "$BASE_URL/auth/me"

echo ""
echo ""
echo "✅ LOGIN TEST COMPLETE"
