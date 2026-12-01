# BẢNG BÁO GIÁ ĐỊNH MỨC & CƠ CHẾ ĐẶT CỌC VẬN CHUYỂN NGỰA ĐUA

---

## 1. Mô Hình Cấu Trúc Chi Phí

Vận chuyển ngựa đua áp dụng cấu trúc: **Chi phí cố định chuyến xe (Base Vehicle Fixed Cost) + Chi phí biến đổi theo đầu ngựa (Per-Horse Variable Cost)** thay vì tính lũy tiến đơn giản ($1 \text{ con } = 1,000; 2 \text{ con } = 2,000$).

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                             TỔNG BÁO GIÁ                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  [1] TRANSPORT_FEE: Cước xe cơ bản + Phụ phí tải trọng theo đầu ngựa        │
│  [2] HORSE_SERVICE_FEE: Dinh dưỡng, điện giải, chăm sóc y tế và đệm rơm      │
│  [3] HANDLING_FEE: Cầu nâng thủy lực, dắt ngựa 2 đầu và khử trùng xe        │
│  [4] COMPLIANCE_FEE: Tờ khai TRACES-NT, hải quan và khám vi mạch trạm BCP   │
│  [5] EMERGENCY_COST: Dự phòng phát sinh (mặc định = 0 khi báo giá)          │
│  [6] OTHER: Bảo hiểm trách nhiệm vận chuyển động vật sống giá trị cao       │
│  ─────────────────────────────────────────────────────────────────────────  │
│  = Subtotal + Thuế VAT 20%                                                  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Phân Cấp Dòng Xe Vận Chuyển
* **Tier S (2–3 ngựa):** Xe tải nhẹ $3.5\text{t} - 7.5\text{t}$, khoang đôi hoặc 3 ngăn rộng rãi.
* **Tier M (4–6 ngựa):** Xe tải trung $12\text{t} - 18\text{t}$, vách ngăn trượt chống sốc, camera khoang.
* **Tier L (7–9 ngựa):** Xe tải nặng $26\text{t}$, kiểm soát vi khí hậu 2 chiều, lối đi riêng cho người áp tải.

---

## 2. Bảng Biểu Phí Định Mức Chuẩn

> **Bảng giá do hệ thống quản lý.** Các đơn giá bên dưới là **dữ liệu khởi tạo** của bảng giá "Default price list" (`PriceList` / `PriceListItem`, xem UC-78 và UC-79). Logistics Manager tạo, nhân bản, sửa và kích hoạt bảng giá qua API `/api/v1/price-lists`; hóa đơn `QUOTATION`, `DEPOSIT`, `FINAL` luôn lấy giá, thuế và tỷ lệ cọc từ bảng giá đang active. Công thức (phân tier theo số ngựa, số lượng theo `unit`) vẫn nằm trong code. Hóa đơn đã lưu giữ nguyên các dòng phí. Các bảng ví dụ ở mục 3 và 5 tính theo bảng giá mặc định.

Toàn bộ các dòng phí được ánh xạ trực tiếp theo `invoice_item_type`:

| `item_type` | `description` | Đơn vị | `unit_price` | Ghi chú |
|---|---|:---:|:---:|---|
| `TRANSPORT_FEE` | Cước xe cơ bản Tier S (2–3 ngựa) | Chuyến | 1,600.00 | Chi phí xe nhỏ, tài xế, nhiên liệu và vé phà/hầm |
| `TRANSPORT_FEE` | Cước xe cơ bản Tier M (4–6 ngựa) | Chuyến | 2,400.00 | Chi phí xe trung tải, nhiên liệu và vé phà/hầm |
| `TRANSPORT_FEE` | Cước xe cơ bản Tier L (7–9 ngựa) | Chuyến | 3,400.00 | Chi phí xe tải nặng, 2 tài xế luân phiên và vé phà/hầm |
| `TRANSPORT_FEE` | Phụ phí khoang & tải trọng | Ngựa | 120.00 | Phụ tải theo khối lượng từng cá thể |
| `HORSE_SERVICE_FEE` | Khẩu phần dinh dưỡng & nước điện giải | Ngựa / Ngày | 35.00 | Cỏ Timothy, cám hạt và dung dịch điện giải |
| `HORSE_SERVICE_FEE` | Chăm sóc y tế & lót rơm vô trùng | Ngựa | 110.00 | Giám sát sinh hiệu định kỳ và đệm rơm khử trùng |
| `HANDLING_FEE` | Dắt ngựa sàn nâng an toàn & e-POD | Ngựa | 50.00 | Dẫn ngựa lên/xuống cầu nâng và lập biên bản 2 đầu |
| `HANDLING_FEE` | Khử trùng sinh học xe chuyên dụng | Chuyến | 150.00 | Khử trùng toàn bộ thùng xe trước và sau chuyến |
| `COMPLIANCE_FEE` | Khai báo kiểm dịch TRACES-NT & hải quan | Bộ hồ sơ | 250.00 | Phí thủ tục hành chính xuất nhập cảnh |
| `COMPLIANCE_FEE` | Khám lâm sàng & kiểm tra vi mạch tại BCP | Ngựa | 90.00 | Lệ phí thú y chính thức tại Trạm Kiểm soát Biên giới |
| `EMERGENCY_COST` | Chi phí phát sinh khẩn cấp | Phát sinh | 0.00 | Báo giá ban đầu để 0, chỉ tính khi quyết toán FINAL |
| `OTHER` | Bảo hiểm vận tải equine | Ngựa | 80.00 | Bảo hiểm trách nhiệm dân sự vận chuyển |

---

## 3. Bảng Tra Báo Giá Gợi Ý Nhanh: Từ 1 Đến 9 Con Ngựa (Hành Trình Mẫu 2 Ngày)

*(Lưu ý: Hệ thống hỗ trợ công thức báo giá tự động từ **1 đến 9 con ngựa**; đơn 1 con áp dụng xe **Tier S (1–3 ngựa)** cùng bảng dưới đây minh họa chi tiết từ 2–9 con).*

| Số ngựa | Dòng xe | `TRANSPORT_FEE` | `HORSE_SERVICE_FEE` | `HANDLING_FEE` | `COMPLIANCE_FEE` + `OTHER` | `Subtotal` | Thuế VAT 20% | `Grand Total` | `DEPOSIT` (40%) | `FINAL` (60%) | Bình quân / con |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **2 con** | Tier S | 1,840.00 | 360.00 | 250.00 | 590.00 | **3,040.00** | 608.00 | **3,648.00** | **1,459.20** | 2,188.80 | **1,824.00** |
| **3 con** | Tier S | 1,960.00 | 540.00 | 300.00 | 760.00 | **3,560.00** | 712.00 | **4,272.00** | **1,708.80** | 2,563.20 | **1,424.00** |
| **4 con** | Tier M | 2,880.00 | 720.00 | 350.00 | 930.00 | **4,880.00** | 976.00 | **5,856.00** | **2,342.40** | 3,513.60 | **1,464.00** |
| **5 con** | Tier M | 3,000.00 | 900.00 | 400.00 | 1,100.00 | **5,400.00** | 1,080.00 | **6,480.00** | **2,592.00** | 3,888.00 | **1,296.00** |
| **6 con** | Tier M | 3,120.00 | 1,080.00 | 450.00 | 1,270.00 | **5,920.00** | 1,184.00 | **7,104.00** | **2,841.60** | 4,262.40 | **1,184.00** |
| **7 con** | Tier L | 4,240.00 | 1,260.00 | 500.00 | 1,440.00 | **7,440.00** | 1,488.00 | **8,928.00** | **3,571.20** | 5,356.80 | **1,275.43** |
| **8 con** | Tier L | 4,360.00 | 1,440.00 | 550.00 | 1,610.00 | **7,960.00** | 1,592.00 | **9,552.00** | **3,820.80** | 5,731.20 | **1,194.00** |
| **9 con** | Tier L | 4,480.00 | 1,620.00 | 600.00 | 1,780.00 | **8,480.00** | 1,696.00 | **10,176.00** | **4,070.40** | 6,105.60 | **1,130.67** |

### Hiệu Quả Quy Mô
* Đơn hàng 2 con: Chi phí bình quân 1,824.00 / con.
* Đơn hàng 6 con (đầy xe Tier M): Chi phí bình quân 1,184.00 / con (tiết kiệm 35%).
* Đơn hàng 9 con (đầy xe Tier L): Chi phí bình quân 1,130.67 / con (tiết kiệm gần 40%).

---

## 4. Công Thức Tính Toán Báo Giá Tự Động

```typescript
interface QuotationInput {
  horseCount: number;  // 1 đến 9 (Tier S: 1–3, Tier M: 4–6, Tier L: 7–9)
  transitDays: number; // Mặc định: 2
}

interface QuotationOutput {
  vehicleTier: "TIER_S" | "TIER_M" | "TIER_L";
  items: Array<{
    itemType: "TRANSPORT_FEE" | "HORSE_SERVICE_FEE" | "HANDLING_FEE" | "COMPLIANCE_FEE" | "EMERGENCY_COST" | "OTHER";
    description: string;
    quantity: number;
    unitPrice: number;
    lineAmount: number;
  }>;
  subtotal: number;
  taxAmount: number;
  grandTotal: number;
  depositAmount: number;
  finalBalance: number;
}

export function generateEquineQuotation(input: QuotationInput): QuotationOutput {
  const { horseCount, transitDays = 2 } = input;
  
  let baseTruckRate = 1600;
  let vehicleTier: "TIER_S" | "TIER_M" | "TIER_L" = "TIER_S";
  let truckName = "Tier S (2-3 horses)";

  if (horseCount > 6) {
    baseTruckRate = 3400;
    vehicleTier = "TIER_L";
    truckName = "Tier L (7-9 horses)";
  } else if (horseCount > 3) {
    baseTruckRate = 2400;
    vehicleTier = "TIER_M";
    truckName = "Tier M (4-6 horses)";
  }

  const items: QuotationOutput["items"] = [
    {
      itemType: "TRANSPORT_FEE",
      description: `Cước xe cơ bản ${truckName} & vé phà biển Eurotunnel`,
      quantity: 1,
      unitPrice: baseTruckRate,
      lineAmount: baseTruckRate,
    },
    {
      itemType: "TRANSPORT_FEE",
      description: `Phụ cước phân bổ tải trọng và khoang chống sốc (${horseCount} cá thể)`,
      quantity: horseCount,
      unitPrice: 120,
      lineAmount: horseCount * 120,
    },
    {
      itemType: "HORSE_SERVICE_FEE",
      description: `Khẩu phần dinh dưỡng cỏ Timothy & nước điện giải (${transitDays} ngày)`,
      quantity: horseCount * transitDays,
      unitPrice: 35,
      lineAmount: horseCount * transitDays * 35,
    },
    {
      itemType: "HORSE_SERVICE_FEE",
      description: `Dịch vụ chuyên viên chăm sóc Escort & đệm rơm vô trùng khoang`,
      quantity: horseCount,
      unitPrice: 110,
      lineAmount: horseCount * 110,
    },
    {
      itemType: "HANDLING_FEE",
      description: `Dắt ngựa lên/xuống sàn nâng thủy lực an toàn & đối soát e-POD 2 đầu`,
      quantity: horseCount,
      unitPrice: 50,
      lineAmount: horseCount * 50,
    },
    {
      itemType: "HANDLING_FEE",
      description: `Khử trùng sinh học xe chuyên dụng đạt chuẩn dịch tễ Châu Âu`,
      quantity: 1,
      unitPrice: 150,
      lineAmount: 150,
    },
    {
      itemType: "COMPLIANCE_FEE",
      description: `Lệ phí mở bộ hồ sơ xuất nhập khẩu kiểm dịch TRACES-NT & hải quan`,
      quantity: 1,
      unitPrice: 250,
      lineAmount: 250,
    },
    {
      itemType: "COMPLIANCE_FEE",
      description: `Lệ phí khám thú y lâm sàng & đối soát vi mạch tại trạm kiểm soát BCP`,
      quantity: horseCount,
      unitPrice: 90,
      lineAmount: horseCount * 90,
    },
    {
      itemType: "OTHER",
      description: `Bảo hiểm trách nhiệm dân sự vận chuyển động vật sống giá trị cao`,
      quantity: horseCount,
      unitPrice: 80,
      lineAmount: horseCount * 80,
    },
  ];

  const subtotal = items.reduce((sum, item) => sum + item.lineAmount, 0);
  const taxAmount = Math.round(subtotal * 0.20 * 100) / 100;
  const grandTotal = Math.round((subtotal + taxAmount) * 100) / 100;
  const depositAmount = Math.round(grandTotal * 0.40 * 100) / 100;
  const finalBalance = Math.round((grandTotal - depositAmount) * 100) / 100;

  return {
    vehicleTier,
    items,
    subtotal,
    taxAmount,
    grandTotal,
    depositAmount,
    finalBalance,
  };
}
```

---

## 5. Mẫu Bảng Báo Giá Chi Tiết (Ví Dụ Đơn Hàng 4 Ngựa)

### Chi Tiết Dòng Phí

| STT | `item_type` | `description` | `quantity` | `unit_price` | `line_amount` |
|:---:|---|---|:---:|:---:|:---:|
| 1 | `TRANSPORT_FEE` | Cước xe cơ bản Tier M (4-6 horses) & vé phà Eurotunnel | 1 | 2,400.00 | 2,400.00 |
| 2 | `TRANSPORT_FEE` | Phụ cước phân bổ tải trọng và khoang chống sốc (4 cá thể) | 4 | 120.00 | 480.00 |
| 3 | `HORSE_SERVICE_FEE` | Khẩu phần dinh dưỡng cỏ Timothy & nước điện giải (2 ngày) | 8 | 35.00 | 280.00 |
| 4 | `HORSE_SERVICE_FEE` | Dịch vụ chuyên viên chăm sóc Escort & đệm rơm vô trùng khoang | 4 | 110.00 | 440.00 |
| 5 | `HANDLING_FEE` | Dắt ngựa lên/xuống sàn nâng thủy lực an toàn & đối soát e-POD 2 đầu | 4 | 50.00 | 200.00 |
| 6 | `HANDLING_FEE` | Khử trùng sinh học xe chuyên dụng đạt chuẩn dịch tễ Châu Âu | 1 | 150.00 | 150.00 |
| 7 | `COMPLIANCE_FEE` | Lệ phí mở bộ hồ sơ xuất nhập khẩu kiểm dịch TRACES-NT & hải quan | 1 | 250.00 | 250.00 |
| 8 | `COMPLIANCE_FEE` | Lệ phí khám thú y lâm sàng & đối soát vi mạch tại trạm kiểm soát BCP | 4 | 90.00 | 360.00 |
| 9 | `OTHER` | Bảo hiểm trách nhiệm dân sự vận chuyển động vật sống giá trị cao | 4 | 80.00 | 320.00 |

### Bảng Tổng Hợp Tài Chính
* **Subtotal:** 4,880.00
* **Thuế VAT (20%):** 976.00
* **Grand Total:** 5,856.00
* **Tỷ lệ cọc quy định:** 40%
* **DEPOSIT:** 2,342.40
* **Còn lại ở FINAL:** 3,513.60

---

## 6. Cơ Chế Đặt Cọc & Vòng Đời Quyết Toán

```
[Khách Gửi Đơn Booking] 
          │
          ▼
[LM Duyệt Đơn (Tạo Transport CREATED) & Lập TransportPlan (DRAFT)]
          │
          ▼
[LM Lập Báo Giá QUOTATION & Hóa Đơn Cọc DEPOSIT (40%)]
          │
          ├──> [Khách Thanh Toán Cọc Thành Công: DEPOSIT PAID]
          │          │
          │          ▼
          │    [TransportPlan Chuyển APPROVED] ──> [Gán Xe & Nhân Sự]
          │          │
          │          ▼
          │    [Khởi Hành & Giám Sát Vận Hành]
          │          │
          │          ▼
          │    [Hoàn Tất Giao Ngựa: Ký e-POD (Transport COMPLETED)]
          │          │
          │          ▼
          └──> [LM Bấm Lập Hóa Đơn FINAL]
                     │
                     ▼
        ┌─────────────────────────────────────────────────────────┐
        │  Tổng Chi Phí Thực Tế Chuyến Đi:         5,856.00       │
        │  Khấu Trừ Đặt Cọc (isDepositDeduction): -2,342.40       │
        │  ─────────────────────────────────────────────────────  │
        │  SỐ TIỀN CÒN PHẢI THANH TOÁN (60%):      3,513.60       │
        └─────────────────────────────────────────────────────────┘
```

### Quy Tắc Nghiệp Vụ
1. **Tỷ lệ cọc:** Mức cọc mặc định là 40% giá trị báo giá. Tỷ lệ là `deposit_rate` của bảng giá đang active, cấu hình từ 0% đến 100% (UC-78 BR-012); khuyến nghị giữ trong khoảng 30%–50%.
2. **Khấu trừ cọc tự động:** Tiền cọc không hoàn trả bằng tiền mặt. Khi lập hóa đơn `FINAL`, hệ thống tự động sinh 1 dòng khấu trừ mang số tiền âm đúng bằng số cọc đã thu (`isDepositDeduction = true`).
3. **Kích hoạt kế hoạch vận chuyển:** Kế hoạch vận chuyển `TransportPlan` chuyển từ `DRAFT` sang `APPROVED` ngay khi hóa đơn `DEPOSIT` đạt trạng thái `PAID`.
4. **Chính sách hủy đơn sau khi cọc (B12 / BR-078):**
   * Khi Logistics Manager thực hiện hủy đàm phán cho Booking `APPROVED` trước khi xe khởi hành (`IN_TRANSIT`), các hóa đơn chưa thanh toán (`DRAFT`, `ISSUED`, `OVERDUE`) chuyển sang `CANCELLED`; các khoản đặt cọc / hóa đơn đã thanh toán (`PAID`, `PARTIALLY_PAID`) **không được hoàn lại** (`No refund policy`, nhất quán với UC-10 và `BOOKING_CANCELLATION_CASCADE.md`).

---
*Cập nhật lần cuối: 19/10/2026.*
