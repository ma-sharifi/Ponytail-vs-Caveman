# Shop fixture

A small, realistic plain-Java shop domain used as the **benchmark corpus** for the
Ponytail vs Caveman workshop. It intentionally mirrors the fixture from the
[`graphify-token-demo`](https://github.com/ma-sharifi/graphify-token-demo) so the
numbers are comparable across workshops.

No framework, no build tool required — it compiles with `javac`.

## Packages

| Package | Responsibility |
|---|---|
| `com.example.shop.model` | `Money`, `Product`, `Customer`, `Order`, `OrderLine`, `OrderStatus` |
| `com.example.shop.inventory` | Stock levels and reservation |
| `com.example.shop.pricing` | Discount codes |
| `com.example.shop.payment` | Payment gateway + service |
| `com.example.shop.order` | `OrderService` checkout flow, repository |
| `com.example.shop.notification` | Order emails |

## Compile & run

```bash
cd shop
find src -name '*.java' > sources.txt
javac -d out @sources.txt
java -cp out com.example.shop.ShopApp
```

Expected output:

```
Email to ada@example.com: order O-1001 confirmed, total EUR 44.09
Checkout approved: true (approved), total EUR 44.09
```

This corpus is what the benchmark feeds to the **Caveman** compressor (how many
input tokens does the code cost, before vs after compression) and what the
**Ponytail** scenario extends (implementing one feature the over-engineered way
vs the minimal way).
