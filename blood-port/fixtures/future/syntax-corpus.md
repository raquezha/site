---
title: "Future syntax corpus"
date: "2026-12-28"
status: "published"
---
## Blood

```blood
pub fn daily(remaining: i64, days: i64) -> i64 {
    if days <= 0 || remaining <= 0 { 0 } else { remaining / days }
}
```

## Rust

```rust
fn main() {
    let remaining: i64 = 715100;
    println!("{}", remaining / 12);
}
```

## Kotlin

```kotlin
data class Bill(val id: String, val paid: Boolean = false)
fun route(bill: Bill): Boolean = !bill.paid
```

## Swift

```swift
struct Bill {
    let amount: Int
    func remaining(days: Int) -> Int { amount / days }
}
```

## TypeScript

```typescript
interface Bill { amount: number; paid: boolean }
const route = (b: Bill): number => b.paid ? 0 : b.amount;
```

## Python

```python
def daily(remaining: int, days: int) -> int:
    return remaining // days if days > 0 else 0
```

## JSON

```json
{"amount": 715100, "paid": false, "label": "Electricity"}
```

## SQL

```sql
SELECT id, amount FROM bills WHERE paid = FALSE ORDER BY id;
```

## YAML

```yaml
environment:
  enabled: true
  ports: [8080, 443]
  image: "example:1.0"
```

## CSS

```css
.card:hover, #main {
  padding: 12px 1rem;
  color: var(--content-primary);
}
```

## C++

```cpp
int main() { return 0; }
```
