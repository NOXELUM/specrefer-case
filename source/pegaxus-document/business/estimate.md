# THUẬT TOÁN & CÔNG THỨC TỰ ĐỘNG GỢI Ý KHOẢNG CÁCH VÀ THỜI GIAN VẬN CHUYỂN
## (Auto-Estimation Formula for Transport Plan: Distance & Duration)

---

## 1. Mục Đích & Bối Cảnh Nghiệp Vụ

Khi Quản lý Điều phối Logistics (`LOGISTICS_MANAGER`) mở màn hình lập Kế hoạch Vận chuyển Tổng thể (`CreateTransportPlanPage` / Endpoint TP1), hệ thống chỉ có sẵn các dữ liệu ban đầu kế thừa từ đơn hàng (`Booking`):
* Điểm xuất phát: Tọa độ GPS (`originLatitude`, `originLongitude`), địa chỉ, quốc gia (`originCountry`).
* Điểm đến: Tọa độ GPS (`destinationLatitude`, `destinationLongitude`), địa chỉ, quốc gia (`destinationCountry`).
* Thời gian xuất phát dự kiến: `plannedStartAt` (mặc định lấy theo `requestedDepartureDate` của khách).

Tính năng **"Tự động gợi ý" (Auto-Estimate)** sẽ tự động tính toán và điền sẵn 3 trường thông tin vào form:
1. **`estimatedDistanceKm`**: Khoảng cách ước tính toàn tuyến (km).
2. **`estimatedDurationMinutes`**: Tổng thời gian hành trình ước tính (phút).
3. **`plannedEndAt`**: Thời điểm kết thúc dự kiến ($\text{plannedStartAt} + \text{estimatedDurationMinutes}$).

---

## 2. Công Thức Tính Khoảng Cách Ước Tính (`estimatedDistanceKm`)

Do không thể đo đường chim bay tuyệt đối trên thực tế, khoảng cách đường bộ cho xe tải chở ngựa chuyên dụng tại Châu Âu & UK được tính qua 3 bước:

### Bước 1: Tính khoảng cách đường cong mặt cầu (Haversine Formula - $D_{\text{crow}}$)
Khoảng cách chim bay giữa 2 điểm tọa độ $A(\text{lat}_1, \text{lng}_1)$ và $B(\text{lat}_2, \text{lng}_2)$:

$$\Delta \text{lat} = \text{radians}(\text{lat}_2 - \text{lat}_1)$$
$$\Delta \text{lng} = \text{radians}(\text{lng}_2 - \text{lng}_1)$$
$$a = \sin^2\left(\frac{\Delta \text{lat}}{2}\right) + \cos(\text{radians}(\text{lat}_1)) \times \cos(\text{radians}(\text{lat}_2)) \times \sin^2\left(\frac{\Delta \text{lng}}{2}\right)$$
$$c = 2 \times \arctan2(\sqrt{a}, \sqrt{1 - a})$$
$$D_{\text{crow}} = R \times c \quad (\text{với } R = 6,371\text{ km là bán kính Trái Đất})$$

---

### Bước 2: Hệ số uốn lượn mạng lưới đường bộ Châu Âu ($k_{\text{road}}$)
Xe tải chở ngựa phải chạy trên hệ thống cao tốc (Autoroute/Autobahn/Motorway) và đường vành đai tránh đô thị đông đúc, không thể đi đường thẳng:
* **Hệ số chuẩn hóa:** $k_{\text{road}} = 1.30$ (Đường bộ dài hơn đường chim bay $30\%$).

---

### Bước 3: Phụ gia tuyến vượt biển qua eo biển Manche ($D_{\text{crossing}}$)
Nếu lộ trình có cặp quốc gia giữa **Vương quốc Anh (UK)** và **Lục địa Châu Âu (EU)**:
* Xe phải đi qua phà biển (Ferry Dover $\leftrightarrow$ Calais) hoặc Tàu hỏa hầm eo biển Eurotunnel (Folkestone $\leftrightarrow$ Coquelles).
* Khoảng cách dắt xe chuyển làn tại cảng biển và đoạn đường ngầm/vượt biển tương đương:
  $$D_{\text{crossing}} = 50\text{ km}$$
* Nếu là tuyến đường bộ hoàn toàn trên lục địa hoặc trong nội địa UK: $D_{\text{crossing}} = 0\text{ km}$.

---

### 👉 CÔNG THỨC TỔNG KHOẢNG CÁCH:

$$\mathbf{estimatedDistanceKm} = \mathbf{round}\Big((D_{\text{crow}} \times 1.30) + D_{\text{crossing}}, \ 1\Big)$$

---

## 3. Công Thức Tính Thời Gian Hành Trình Ước Tính (`estimatedDurationMinutes`)

Tổng thời gian chuyến đi bao gồm 4 thành phần cấu thành (không tính thời gian dắt ngựa lên/xuống xe theo quy chuẩn nghiệp vụ):

$$\mathbf{estimatedDurationMinutes} = T_{\text{drive}} + T_{\text{rest\_short}} + T_{\text{rest\_long}} + T_{\text{crossing}}$$

### Thành phần 1: Thời gian lái xe lăn bánh thuần túy ($T_{\text{drive}}$)
* **Vận tốc hành trình an toàn xe chở ngựa:** $V_{\text{safe}} = 68\text{ km/h}$ (Quy chuẩn giới hạn tốc độ xe chở động vật sống trên cao tốc Châu Âu là $80 - 90\text{ km/h}$, tính bù trừ nút giao đô thị).
$$T_{\text{drive}} = \left(\frac{estimatedDistanceKm}{68}\right) \times 60 \quad (\text{phút})$$

---

### Thành phần 2: Thời gian dừng nghỉ phúc lợi ngựa định kỳ (BR-033 - $T_{\text{rest\_short}}$)
* **Quy tắc BR-033:**
  * Thời gian xe chạy liên tục trên một chặng đường bộ không được vượt quá **24 giờ** (đã nới từ 8 giờ ngày 27/10/2026: ngựa đã đăng ký có giấy tờ, xe chất đầy đủ thiết bị, có quy trình cho ăn uống chuẩn thì được đi).
  * Cứ sau mỗi $4.5$ giờ lái xe ($270$ phút) mà còn chặng kế tiếp, bắt buộc dừng nghỉ **$45$ phút** để kiểm tra thông gió, cho ngựa uống nước điện giải và kiểm tra dây chằng an toàn (không hạ tải ngựa). Chặng cuối của chuyến không cần nghỉ sau nó.
$$\text{Số lần dừng nghỉ} = \left\lfloor \frac{T_{\text{drive}}}{270} \right\rfloor$$
$$T_{\text{rest\_short}} = \text{Số lần dừng nghỉ} \times 45 \quad (\text{phút})$$

---

### Thành phần 3: Thời gian trạm nghỉ 24 giờ đối với hành trình dài (BR-034 - $T_{\text{rest\_long}}$)
* **Quy tắc BR-034:** Nếu thời gian di chuyển dự kiến cộng dồn vượt quá **$24$ giờ** ($1,440$ phút):
  * Xe bắt buộc phải dừng tại **Trạm Kiểm soát Thú y Phê duyệt (Approved Control Post)**.
  * Toàn bộ ngựa phải hạ tải vào chuồng đệm rơm nghỉ ngơi trọn vẹn **$24$ giờ liên tục** ($1,440$ phút) trước khi chạy tiếp chặng 2:
$$\text{Nếu } (T_{\text{drive}} + T_{\text{rest\_short}} + T_{\text{crossing}}) > 1,440 \implies T_{\text{rest\_long}} = 1,440 \quad (\text{phút})$$
$$\text{Ngược lại } \implies T_{\text{rest\_long}} = 0 \quad (\text{phút})$$

---

### Thành phần 4: Thời gian thủ tục biên giới & Vượt phà/hầm ($T_{\text{crossing}}$)
* Tuyến nội địa hoặc nội khối Schengen (ví dụ: Pháp $\rightarrow$ Đức, Bỉ $\rightarrow$ Hà Lan): $T_{\text{crossing}} = 0\text{ phút}$.
* Tuyến xuyên biên giới **UK $\leftrightarrow$ EU** (phải qua eo biển Manche):
  * Thủ tục kiểm tra chứng nhận thú y tại Trạm Kiểm soát Biên giới (BCP): $90\text{ phút}$.
  * Thủ tục thông quan hải quan xuất nhập cảnh: $45\text{ phút}$.
  * Thời gian qua hầm Eurotunnel hoặc phà biển (bao gồm xếp xe): $105\text{ phút}$.
  $$\implies T_{\text{crossing}} = 240\text{ phút} \quad (4\text{ giờ})$$

*(Lưu ý: Không cộng thời gian dắt ngựa hai đầu $T_{\text{handling}}$ vào ước tính hành trình).*

---

## 4. Tự Động Xác Định Ngày Giờ Kết Thúc Dự Kiến (`plannedEndAt`)

Sau khi tính được `estimatedDurationMinutes`, hệ thống tự động suy ra mốc thời gian kết thúc kế hoạch:

$$\mathbf{plannedEndAt} = \mathbf{new Date}\big(\text{plannedStartAt.getTime}() + estimatedDurationMinutes \times 60,000\big).\mathbf{toISOString}()$$

Đảm bảo $100\%$ vượt qua validation: $\text{plannedEndAt} > \text{plannedStartAt}$.

---

## 5. Bảng Tra Cứu Benchmark Một Số Tuyến Điển Hình (Châu Âu & UK)

Bảng đối soát mẫu kiểm tra độ chính xác của công thức (đã loại trừ thời gian dắt ngựa):

| Cặp Tuyến Đường | Loại Hành Trình | Cự Ly Chim Bay ($D_{\text{crow}}$) | Khoảng Cách Ước Tính (`estimatedDistanceKm`) | Thời Gian Lái ($T_{\text{drive}}$) | Thời Gian Nghỉ & Cửa Khẩu | Tổng Phút Ước Tính (`estimatedDurationMinutes`) | Quy Đổi Giờ : Phút |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Paris (FR) $\rightarrow$ Brussels (BE)** | Nội khối Schengen | $264\text{ km}$ | **$343.2\text{ km}$** | $303\text{ p}$ | $45\text{ p (nghỉ)}$ | **$348\text{ phút}$** | ~ 5 giờ 48 phút |
| **Chantilly (FR) $\rightarrow$ Newmarket (UK)** | Qua eo biển (BCP) | $378\text{ km}$ | **$541.4\text{ km}$** | $478\text{ p}$ | $45\text{ p (nghỉ)} + 240\text{ p (BCP/hầm)}$ | **$763\text{ phút}$** | ~ 12 giờ 43 phút |
| **Deauville (FR) $\rightarrow$ Ascot (UK)** | Qua eo biển (BCP) | $268\text{ km}$ | **$398.4\text{ km}$** | $351\text{ p}$ | $45\text{ p (nghỉ)} + 240\text{ p (BCP/hầm)}$ | **$636\text{ phút}$** | ~ 10 giờ 36 phút |
| **Cologne (DE) $\rightarrow$ Paris (FR)** | Nội khối Schengen | $402\text{ km}$ | **$522.6\text{ km}$** | $461\text{ p}$ | $45\text{ p (nghỉ)}$ | **$506\text{ phút}$** | ~ 8 giờ 26 phút |
| **London (UK) $\rightarrow$ Edinburgh (UK)** | Nội địa UK | $534\text{ km}$ | **$694.2\text{ km}$** | $612\text{ p}$ | $90\text{ p (2 lần nghỉ)}$ | **$702\text{ phút}$** | ~ 11 giờ 42 phút |
| **Paris (FR) $\rightarrow$ Madrid (ES)** | Đường dài EU (< 24h) | $1,053\text{ km}$ | **$1,368.9\text{ km}$** | $1,208\text{ p}$ | $180\text{ p (4 lần nghỉ)}$ | **$1,388\text{ phút}$** | ~ 23 giờ 8 phút (chưa chạm 24h) |
| **Paris (FR) $\rightarrow$ Seville (ES)** | Đường dài EU (> 24h kích hoạt BR-034) | $1,440\text{ km}$ | **$1,872.0\text{ km}$** | $1,652\text{ p}$ | $270\text{ p (6 lần nghỉ)} + 1,440\text{ p (BR-034)}$ | **$3,362\text{ phút}$** | ~ 56 giờ 2 phút (2.3 ngày) |

---

## 6. Mã Hàm JavaScript / TypeScript Dùng Trực Tiếp Trong Frontend

Hàm thuần túy (pure function) có thể import vào `CreateTransportPlanPage` hoặc component `TransportPlanMetadataForm` để bấm nút **"Tự Động Gợi Ý"**:

```typescript
export interface CoordinatePoint {
  latitude: number;
  longitude: number;
  country: string;
}

export interface EstimationResult {
  estimatedDistanceKm: number;
  estimatedDurationMinutes: number;
  plannedEndAt: string;
}

export function autoEstimateTransportMetrics(
  origin: CoordinatePoint,
  destination: CoordinatePoint,
  plannedStartAt: string
): EstimationResult {
  // 1. Tính khoảng cách Haversine (km)
  const toRad = (value: number) => (value * Math.PI) / 180;
  const R = 6371; // Bán kính Trái Đất (km)
  const dLat = toRad(destination.latitude - origin.latitude);
  const dLng = toRad(destination.longitude - origin.longitude);
  
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRad(origin.latitude)) *
      Math.cos(toRad(destination.latitude)) *
      Math.sin(dLng / 2) *
      Math.sin(dLng / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  const dCrow = R * c;

  // 2. Xác định tuyến có qua eo biển UK <-> EU không
  const isUK = (country: string) => /united kingdom|uk|great britain|england|scotland|wales/i.test(country);
  const isCrossChannel = (isUK(origin.country) && !isUK(destination.country)) ||
                         (!isUK(origin.country) && isUK(destination.country));

  // 3. Tính khoảng cách ước tính (Hệ số đường bộ 1.30 + phụ cước phà 50km)
  const crossingKm = isCrossChannel ? 50 : 0;
  const estimatedDistanceKm = Math.round((dCrow * 1.30 + crossingKm) * 10) / 10;

  // 4. Tính thời gian lái xe thuần túy (vận tốc 68 km/h)
  const driveMinutes = Math.round((estimatedDistanceKm / 68) * 60);

  // 5. Thời gian dừng nghỉ BR-033 (45 phút sau mỗi 4.5h lái = 270 phút)
  const restStopsCount = Math.floor(driveMinutes / 270);
  const restMinutes = restStopsCount * 45;

  // 6. Thủ tục cửa khẩu BCP & phà biển nếu qua eo biển Manche (240 phút)
  const crossingMinutes = isCrossChannel ? 240 : 0;

  // 7. Nghỉ bắt buộc 24 giờ nếu hành trình di chuyển liên tục > 24 giờ (BR-034: 1440 phút)
  // Không tính thời gian dắt ngựa hai đầu theo quy chuẩn nghiệp vụ
  const subtotalMinutes = driveMinutes + restMinutes + crossingMinutes;
  const longRestMinutes = subtotalMinutes > 1440 ? 1440 : 0;

  const estimatedDurationMinutes = subtotalMinutes + longRestMinutes;

  // 8. Tính plannedEndAt theo ISO 8601
  const startDate = new Date(plannedStartAt);
  const validStartDate = Number.isFinite(startDate.getTime()) ? startDate : new Date();
  const endDate = new Date(validStartDate.getTime() + estimatedDurationMinutes * 60 * 1000);
  const plannedEndAt = endDate.toISOString();

  return {
    estimatedDistanceKm,
    estimatedDurationMinutes,
    plannedEndAt,
  };
}
```

---
*Tài liệu đặc tả thuật toán ước tính được cập nhật chuẩn hóa ngày 02/11/2026.*
