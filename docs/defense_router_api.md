# Defense Router API

## Base URL
- API prefix (project-level): `/api`
- Defense router prefix: `/defense`
- Effective defense base URL: `/api/defense`
- Admin router prefix (for teacher search endpoint): `/admin`
- Effective admin base URL: `/api/admin`

## Shared Schema References (Compact)
Use schema names in endpoint docs to keep this short.

### `JuryItem`
```json
{
  "type": "head | examiner | other",
  "ID": 0
}
```

### `DefenseCreate`
```json
{
  "managementId": 0,
  "resume": "string",
  "justification": "string",
  "challenges": "string | null"
}
```

### `DefenseUpdate`
```json
{
  "defeanseHead": 0,
  "defeanseJury": ["JuryItem"],
  "masterGrade": 0,
  "engineerGrade": 0,
  "startDefenseDate": "datetime",
  "endDefenseDate": "datetime",
  "defenseLocation": 0,
  "reason": "string | null",
  "status": "pending | approved | rejected"
}
```
- All fields optional.
- Field names are exactly as implemented (`defeanseHead`, `defeanseJury`).

### `DefenseDecision`
```json
{
  "status": "pending | approved | rejected",
  "reason": "string | null"
}
```

### `DefenseResponse`
```json
{
  "id": 0,
  "managementId": 0,
  "defeanseHead": 0,
  "defeanseJury": ["JuryItem"],
  "masterGrade": 0,
  "engineerGrade": 0,
  "startDefenseDate": "datetime | null",
  "endDefenseDate": "datetime | null",
  "defenseLocation": 0,
  "reason": "string | null",
  "status": "pending | approved | rejected",
  "resume": "string",
  "justification": "string",
  "challenges": "string | null",
  "createdAt": "datetime",
  "updatedAt": "datetime"
}
```

### `DefenseFullJoin`
```json
{
  "...DefenseResponse": true,
  "management": "ManagementResponse | null",
  "room": "RoomResponse | null"
}
```

### `PaginationResult[T]`
```json
{
  "page": 1,
  "page_size": 10,
  "total": 0,
  "total_pages": 0,
  "items": ["T"]
}
```

### `TeacherPublic`
```json
{
  "id": 0,
  "fullName": "string",
  "email": "email",
  "role": "teacher",
  "birthDate": "date",
  "isActive": true,
  "createdBy": 0,
  "rate": 0,
  "totalAssignedProjects": 0
}
```

## Defense Endpoints

### 1. Create Defense
- **Method/Path:** `POST /api/defense`
- **Auth:** `TEACHER`
- **Purpose:** Create a defense request linked to a management.
- **Request Body:** `DefenseCreate`
- **Response:** `201 Created` with `DefenseResponse`

### 2. Get All Defenses (Paginated)
- **Method/Path:** `GET /api/defense/all`
- **Auth:** `ADMIN | TEACHER | STUDENT`
- **Purpose:** List defenses with optional joined data.
- **Query Params:**
  - `fullJoin: bool = false`
  - `page: int = 1`
  - `limit: int = 10`
- **Response:** `200 OK` with `PaginationResult[DefenseResponse | DefenseFullJoin]`

### 3. Get My Defenses
- **Method/Path:** `GET /api/defense/me`
- **Auth:** `ADMIN | TEACHER | STUDENT`
- **Purpose:** Get defenses visible to current user.
- **Query Params:**
  - `fullJoin: bool = false`
- **Response:** `200 OK` with `list[DefenseResponse | DefenseFullJoin]`

### 4. Get Defense by ID
- **Method/Path:** `GET /api/defense/{id}`
- **Auth:** `ADMIN | TEACHER | STUDENT`
- **Purpose:** Get one defense.
- **Path Params:** `id: int`
- **Query Params:**
  - `fullJoin: bool = false`
- **Response:** `200 OK` with `DefenseResponse | DefenseFullJoin`

### 5. Update Defense (PUT)
- **Method/Path:** `PUT /api/defense/{id}`
- **Auth:** `ADMIN | TEACHER`
- **Purpose:** Update head, jury, schedule, room, grades, or status/reason.
- **Path Params:** `id: int`
- **Request Body:** `DefenseUpdate`
- **Response:** `200 OK` with `DefenseResponse`

### 6. Demand Defense
- **Method/Path:** `PUT /api/defense/{id}/demand`
- **Auth:** `TEACHER`
- **Purpose:** Mark defense demand flow (status transition to pending when valid).
- **Path Params:** `id: int`
- **Request Body:** None
- **Response:** `200 OK` with `DefenseResponse`

### 7. Decision Defense
- **Method/Path:** `PUT /api/defense/{id}/decision`
- **Auth:** `ADMIN`
- **Purpose:** Approve/reject pending defense.
- **Path Params:** `id: int`
- **Request Body:** `DefenseDecision`
- **Response:** `200 OK` with `DefenseResponse`

### 8. Delete Defense
- **Method/Path:** `DELETE /api/defense/{id}`
- **Auth:** `ADMIN`
- **Purpose:** Delete a defense.
- **Path Params:** `id: int`
- **Response:** `204 No Content` (empty body)

## Admin Endpoint (Teacher Search by Email)

### 9. Search Teachers by Email (Partial)
- **Method/Path:** `GET /api/admin/teachers/search/by-email`
- **Auth:** `ADMIN | TEACHER`
- **Purpose:** Search teachers by partial email match with pagination.
- **Query Params:**
  - `email: string` (required, min length 1)
  - `page: int = 1`
  - `page_size: int = 10`
  - `isActive: bool | null = null`
- **Request Body:** None
- **Response:** `200 OK` with `PaginationResult[TeacherPublic]`

## Notes for AI Agent
- Use ISO 8601 for all `datetime` values.
- The requested path `/teacher/seeach/by-email` is a typo.
- Correct implemented path is `/api/admin/teachers/search/by-email`.
