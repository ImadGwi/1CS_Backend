# Room Router API

## Base URL
- API prefix (project-level): `/api`
- Room router prefix: `/room`
- Effective base URL: `/api/room`

## Shared Schema References (Compact)
Use these base schemas to keep endpoint docs short.

### `RoomBase`
```json
{
  "name": "string (max 50)",
  "capacity": 0
}
```

### `RoomCreate`
- Same as `RoomBase`.

### `RoomUpdate`
```json
{
  "name": "string (optional, max 50)",
  "capacity": 0
}
```
- All fields optional.

### `RoomResponse`
```json
{
  "id": 0,
  "name": "string",
  "capacity": 0,
  "createdAt": "datetime",
  "updatedAt": "datetime"
}
```

### `RoomFreeRequest`
```json
{
  "startCheckDate": "datetime",
  "endCheckDate": "datetime"
}
```

### `RoomSchedulePeriod`
```json
{
  "start": "datetime",
  "end": "datetime",
  "defenseId": 0
}
```

### `RoomScheduleResponse`
```json
{
  "periods": ["RoomSchedulePeriod"],
  "firstReservation": "datetime | null",
  "lastReservation": "datetime | null"
}
```

### `PaginationResult[RoomResponse]`
```json
{
  "page": 1,
  "page_size": 10,
  "total": 0,
  "total_pages": 0,
  "items": ["RoomResponse"]
}
```

### `ManagementResponseFullJoin`
Compact shape used by waited groups endpoint.
```json
{
  "id": 0,
  "groupId": 0,
  "topicId": 0,
  "managerId": 0,
  "otherManagers": [0],
  "progress": 0,
  "progressStatus": "in_progress | in_review | completed",
  "createdAt": "datetime",
  "updatedAt": "datetime",
  "group": "GroupInfoResponse | null",
  "topic": "TopicResponse | null",
  "teacher": "TeacherPublic | null"
}
```

## Endpoints

### 1. Create Room
- **Method/Path:** `POST /api/room`
- **Auth:** `ADMIN`
- **Purpose:** Create a new room.
- **Request Body:** `RoomCreate`
- **Response:** `201 Created` with `RoomResponse`

### 2. Get All Rooms (Paginated)
- **Method/Path:** `GET /api/room/all`
- **Auth:** `ADMIN | TEACHER | STUDENT`
- **Purpose:** Retrieve rooms with pagination.
- **Query Params:**
  - `page: int = 1`
  - `limit: int = 10`
- **Response:** `200 OK` with `PaginationResult[RoomResponse]`

### 3. Update Room
- **Method/Path:** `PUT /api/room/{id}`
- **Auth:** `ADMIN`
- **Purpose:** Update room fields.
- **Path Params:** `id: int`
- **Request Body:** `RoomUpdate`
- **Response:** `200 OK` with `RoomResponse`

### 4. Delete Room
- **Method/Path:** `DELETE /api/room/{id}`
- **Auth:** `ADMIN`
- **Purpose:** Delete a room.
- **Path Params:** `id: int`
- **Response:** `204 No Content` (empty body)

### 5. Get Room Schedule
- **Method/Path:** `GET /api/room/{id}/schedule`
- **Auth:** `ADMIN | TEACHER | STUDENT`
- **Purpose:** Get reservation periods for a room.
- **Path Params:** `id: int`
- **Response:** `200 OK` with `RoomScheduleResponse`

### 6. Get Free Rooms in a Time Window
- **Method/Path:** `POST /api/room/free`
- **Auth:** `ADMIN | TEACHER | STUDENT`
- **Purpose:** Return rooms that have no defense conflict in the given window.
- **Request Body:** `RoomFreeRequest`
- **Response:** `200 OK` with `list[RoomResponse]`

### 7. Get Waited Groups (Need Room Assignment)
- **Method/Path:** `GET /api/room/waited-groups`
- **Auth:** Not enforced in current router function.
- **Purpose:** Return management records whose defense has a scheduled time but no assigned room.
- **Request Body:** None
- **Response:** `200 OK` with `list[ManagementResponseFullJoin]`

### 8. Get Room by ID
- **Method/Path:** `GET /api/room/{id}`
- **Auth:** `ADMIN | TEACHER | STUDENT`
- **Purpose:** Get one room by identifier.
- **Path Params:** `id: int`
- **Response:** `200 OK` with `RoomResponse`

## Notes for AI Agent
- Prefer schema names instead of repeating full objects.
- `datetime` values should be sent in ISO 8601 format.
- `GET /waited-groups` currently has no body and no role dependency in router code.
