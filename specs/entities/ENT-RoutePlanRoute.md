# ENT-RoutePlanRoute: RoutePlanRoute
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:311-342
# 14. `RoutePlanRoute`

**Cập nhật BE:** bổ sung `service_type`, `provider_reference`, `outsourcing_cost_amount`, `outsourcing_currency` và `superseded_at` để lưu outsource và route change. **V9:** bổ sung `status` (`route_segment_status`); dữ liệu cũ được backfill từ `actual_departure_at`/`actual_arrival_at`.

**Ý nghĩa bảng:** RoutePlanRoute: Bảng trung gian biểu diễn một Route được dùng trong một RoutePlan, gồm thứ tự đi, Driver/Escort phụ trách, provider thuê ngoài và thời gian dự kiến/thực tế của chính lần sử dụng Route đó.

**Business rule quan trọng:**

- `driver_employee_id` và `escort_employee_id` có thể NULL khi plan còn `DRAFT`.
- Chặng nội bộ khi được phân công phải có Driver và Escort đúng role.
- `transport_provider_id` có thể NULL với chặng nội bộ; nếu có giá trị thì chặng là outsource và không được gán vehicle/driver/escort nội bộ.
- Thiết kế hiện tại hỗ trợ một Driver, một Escort và một Provider cho mỗi chặng. Nếu nghiệp vụ cần nhiều người/provider trên cùng chặng, cần tách thành các bảng assignment N-N.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `route_plan_route_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `RoutePlanRoute`. |
| `route_plan_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `RoutePlan.route_plan_id`. |
| `route_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Route.route_id`. |
| `sequence_no` | `int` |  | Yes | Thứ tự chặng trong RoutePlan; duy nhất trong cùng một RoutePlan. |
| `route_type` | `route_type` |  | Yes | Vai trò của Route trong RoutePlanRoute. Enum `route_type`: PRIMARY, BACKUP, RETURN. `RETURN` dùng cho chặng quay về. |
| `status` | `route_segment_status` |  | Yes | Tiến độ chặng (V9). Enum `route_segment_status`: PLANNED, IN_TRANSIT, COMPLETED. Mặc định PLANNED; ghi cùng lúc với `actual_departure_at` (IN_TRANSIT) và `actual_arrival_at` (COMPLETED). |
| `driver_employee_id` | `uuid` | FK | No | Driver phụ trách chặng này. Có thể NULL khi RoutePlan còn DRAFT; phải là Employee có role=DRIVER trước CONFIRMED/ACTIVE. |
| `escort_employee_id` | `uuid` | FK | No | Escort phụ trách chặng này. Phải là Employee có role=ESCORT khi chặng nội bộ được phân công. |
| `transport_provider_id` | `uuid` | FK | No | Provider thực hiện chặng thuê ngoài. NULL nghĩa là chặng nội bộ; có giá trị thì không gán vehicle/driver/escort nội bộ. |
| `planned_departure_at` | `timestamp` |  | No | Thời điểm dự kiến khởi hành của chặng. |
| `planned_arrival_at` | `timestamp` |  | No | Thời điểm dự kiến đến của chặng. |
| `actual_departure_at` | `timestamp` |  | No | Thời điểm khởi hành thực tế. |
| `actual_arrival_at` | `timestamp` |  | No | Thời điểm đến thực tế. |
| `note` | `text` |  | No | Ghi chú bổ sung. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

