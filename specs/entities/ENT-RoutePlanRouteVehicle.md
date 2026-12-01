# ENT-RoutePlanRouteVehicle: RoutePlanRouteVehicle
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:375-385
# 16. `RoutePlanRouteVehicle`

**Ý nghĩa bảng:** RoutePlanRouteVehicle: Bảng trung gian N-N gán Vehicle vào một chặng RoutePlanRoute cụ thể. Nhờ vậy một Transport có thể đi xe -> máy bay -> xe, và cùng một Vehicle có thể được tái sử dụng ở nhiều chuyến/chặng khác nhau.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `route_plan_route_id` | `uuid` | FK | Yes | Chặng cụ thể được gán phương tiện. |
| `vehicle_id` | `uuid` | FK | Yes | Vehicle được sử dụng cho chặng. |
| `assigned_at` | `timestamp` |  | Yes | Thời điểm Vehicle được gán vào chặng. |
| `note` | `text` |  | No | Ghi chú bổ sung. |

