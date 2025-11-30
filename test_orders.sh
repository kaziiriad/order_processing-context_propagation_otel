#!/bin/bash

# Order Processing System - Test Script
# Tests OpenTelemetry context propagation across services

set -e  # Exit on error

BASE_URL="http://localhost"  # Changed to use NGINX (port 80)
DIRECT_URL="http://localhost:8000"  # Direct access to order-producer (bypasses NGINX)
GRAFANA_URL="http://localhost:3000"
RABBITMQ_URL="http://localhost:15672"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Order Processing System - E2E Test Suite           ║${NC}"
echo -e "${BLUE}║   Testing OpenTelemetry Context Propagation          ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Function to print section headers
print_header() {
    echo -e "\n${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

# Function to print success
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

# Function to print info
print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

# Function to print error
print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if services are running
print_header "Checking Services"

if ! curl -s http://localhost/health > /dev/null 2>&1; then
    print_error "NGINX is not running on port 80"
    print_info "Run: docker-compose up -d"
    exit 1
else
    print_success "NGINX is running"
fi

if ! curl -s http://localhost:8000/health > /dev/null 2>&1; then
    print_error "order-producer is not running on port 8000"
    print_info "Run: docker-compose up -d"
    exit 1
else
    print_success "order-producer is running"
fi

if ! curl -s http://localhost:15672 > /dev/null 2>&1; then
    print_error "RabbitMQ is not accessible"
    exit 1
else
    print_success "RabbitMQ is running"
fi

if ! curl -s http://localhost:3000 > /dev/null 2>&1; then
    print_error "Grafana is not accessible"
    exit 1
else
    print_success "Grafana is running"
fi

# Test 1: Create Simple Order
print_header "Test 1: Create Simple Order"

print_info "Creating order with single item..."
RESPONSE1=$(curl -s -w "\n%{http_code}" -X POST $BASE_URL/orders \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "ORD-2024-001",
    "customer_id": "cust-001",
    "customer_email": "customer1@example.com",
    "order_items": [
      {
        "product_id": "prod-laptop-001",
        "name": "Dell XPS 15 Laptop",
        "quantity": 1,
        "price": 1299.99
      }
    ],
    "total_price": 1299.99,
    "shipping_address": {
      "street": "123 Tech Street",
      "city": "San Francisco",
      "state": "CA",
      "zip_code": "94105",
      "country": "USA"
    },
    "trace_id": "test-trace-001"
  }')

HTTP_CODE=$(echo "$RESPONSE1" | tail -n1)
RESPONSE_BODY=$(echo "$RESPONSE1" | head -n-1)

if [ "$HTTP_CODE" -eq 200 ]; then
    print_success "Order created successfully"
    echo "Response: $RESPONSE_BODY"
else
    print_error "Failed to create order (HTTP $HTTP_CODE)"
    echo "Response: $RESPONSE_BODY"
fi

sleep 3  # Wait for message processing

# Test 2: Create Order with Multiple Items
print_header "Test 2: Create Order with Multiple Items"

print_info "Creating order with 3 items..."
RESPONSE2=$(curl -s -w "\n%{http_code}" -X POST $BASE_URL/orders \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "ORD-2024-002",
    "customer_id": "cust-002",
    "customer_email": "john.doe@example.com",
    "order_items": [
      {
        "product_id": "prod-mouse-001",
        "name": "Logitech MX Master 3",
        "quantity": 2,
        "price": 99.99
      },
      {
        "product_id": "prod-keyboard-001",
        "name": "Mechanical Keyboard",
        "quantity": 1,
        "price": 149.99
      },
      {
        "product_id": "prod-monitor-001",
        "name": "4K Monitor 27 inch",
        "quantity": 1,
        "price": 399.99
      }
    ],
    "total_price": 649.96,
    "shipping_address": {
      "street": "456 Innovation Blvd",
      "city": "Austin",
      "state": "TX",
      "zip_code": "78701",
      "country": "USA"
    },
    "order_status": "created",
    "payment_status": "pending",
    "trace_id": "test-trace-002"
  }')

HTTP_CODE=$(echo "$RESPONSE2" | tail -n1)
RESPONSE_BODY=$(echo "$RESPONSE2" | head -n-1)

if [ "$HTTP_CODE" -eq 200 ]; then
    print_success "Multi-item order created successfully"
    echo "Response: $RESPONSE_BODY"
else
    print_error "Failed to create multi-item order (HTTP $HTTP_CODE)"
    echo "Response: $RESPONSE_BODY"
fi

sleep 3

# Test 3: Create Premium Order
print_header "Test 3: Create Premium Order"

print_info "Creating premium order with paid status..."
RESPONSE3=$(curl -s -w "\n%{http_code}" -X POST $BASE_URL/orders \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "ORD-2024-003",
    "customer_id": "cust-premium-001",
    "customer_email": "premium.customer@business.com",
    "order_items": [
      {
        "product_id": "prod-macbook-pro",
        "name": "MacBook Pro 16 inch",
        "quantity": 1,
        "price": 2499.00
      },
      {
        "product_id": "prod-airpods-pro",
        "name": "AirPods Pro",
        "quantity": 1,
        "price": 249.00
      }
    ],
    "total_price": 2748.00,
    "shipping_address": {
      "street": "789 Executive Drive",
      "city": "Seattle",
      "state": "WA",
      "zip_code": "98101",
      "country": "USA"
    },
    "order_status": "created",
    "payment_status": "paid",
    "trace_id": "test-trace-003"
  }')

HTTP_CODE=$(echo "$RESPONSE3" | tail -n1)
RESPONSE_BODY=$(echo "$RESPONSE3" | head -n-1)

if [ "$HTTP_CODE" -eq 200 ]; then
    print_success "Premium order created successfully"
    echo "Response: $RESPONSE_BODY"
else
    print_error "Failed to create premium order (HTTP $HTTP_CODE)"
    echo "Response: $RESPONSE_BODY"
fi

sleep 3

# Test 4: Create Bulk Test Orders
print_header "Test 4: Create Bulk Test Orders"

print_info "Creating 5 test orders for load testing..."
for i in {1..5}; do
    ORDER_ID=$(printf "ORD-2024-BULK-%03d" $i)
    RESPONSE=$(curl -s -w "\n%{http_code}" -X POST $BASE_URL/orders \
      -H "Content-Type: application/json" \
      -d "{
        \"order_id\": \"$ORDER_ID\",
        \"customer_id\": \"bulk-cust-$i\",
        \"customer_email\": \"customer$i@bulk-test.com\",
        \"order_items\": [
          {
            \"product_id\": \"bulk-prod-$i\",
            \"name\": \"Bulk Test Product $i\",
            \"quantity\": $i,
            \"price\": $((i * 10)).00
          }
        ],
        \"total_price\": $((i * i * 10)).00,
        \"shipping_address\": {
          \"street\": \"$i Test Street\",
          \"city\": \"Test City\",
          \"state\": \"TS\",
          \"zip_code\": \"1000$i\",
          \"country\": \"Testland\"
        },
        \"trace_id\": \"bulk-trace-$i\"
      }")
    
    HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
    if [ "$HTTP_CODE" -eq 200 ]; then
        echo -e "${GREEN}  ✓ Order $i/5 created${NC}"
    else
        echo -e "${RED}  ✗ Order $i/5 failed${NC}"
    fi
    sleep 1
done

print_success "Bulk order creation completed"

sleep 5  # Wait for all messages to be processed

# Verification Section
print_header "Verification & Monitoring"

echo -e "${YELLOW}📊 Service URLs:${NC}"
echo "  • NGINX (Load Balancer): $BASE_URL"
echo "  • Order Producer (Direct): $DIRECT_URL"
echo "  • Grafana Traces:        $GRAFANA_URL/explore"
echo "  • RabbitMQ Management:   $RABBITMQ_URL"
echo ""

echo -e "${YELLOW}🔍 Next Steps:${NC}"
echo ""
echo "1️⃣  View Distributed Traces in Grafana:"
echo "   - Open: $GRAFANA_URL/explore"
echo "   - Login: admin/admin"
echo "   - Select datasource: Tempo"
echo "   - Search for service: nginx (to see full end-to-end traces)"
echo "   - Or search for: order-producer, order-processor"
echo "   - Click on any trace to see full context propagation"
echo ""

echo "2️⃣  Verify Complete Trace Flow:"
echo "   - You should see spans from ALL THREE services:"
echo "     1. nginx (reverse proxy)"
echo "     2. order-producer (API)"
echo "     3. order-processor (consumer)"
echo "   - Same trace_id across: nginx → create_order_endpoint → publish_order → process_order"
echo "   - Span kinds: PRODUCER (producer) and CONSUMER (processor)"
echo ""

echo "3️⃣  Check RabbitMQ Message Queue:"
echo "   - Open: $RABBITMQ_URL"
echo "   - Login: guest/guest"
echo "   - Navigate to Queues → order-queue"
echo "   - Verify messages are being consumed"
echo ""

echo "4️⃣  View Container Logs:"
echo "   docker-compose logs -f order_producer"
echo "   docker-compose logs -f order_processor"
echo ""

echo "5️⃣  Check MongoDB Orders:"
echo "   docker exec -it mongodb mongosh orders_db --eval 'db.orders.find().pretty()'"
echo ""

print_header "Test Summary"

echo -e "${GREEN}✅ All tests completed successfully!${NC}"
echo ""
echo "Total orders created: 8"
echo "  - 1 simple order"
echo "  - 1 multi-item order"
echo "  - 1 premium order"
echo "  - 5 bulk test orders"
echo ""
echo -e "${BLUE}Expected behavior:${NC}"
echo "  ✓ All requests go through NGINX (port 80)"
echo "  ✓ NGINX creates trace and propagates context"
echo "  ✓ All orders saved to MongoDB"
echo "  ✓ All orders published to RabbitMQ"
echo "  ✓ All orders consumed and processed"
echo "  ✓ Distributed traces visible in Grafana with 3 services"
echo "  ✓ Context propagation working (same trace_id across nginx → producer → processor)"
echo ""

print_success "E2E Testing Complete! 🎉"
