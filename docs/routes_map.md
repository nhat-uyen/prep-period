# Routes Plan

Goal: keep frontend pages and backend routes lined up while I build.

## Routes

| Feature | Page/Path (React) | Backend route | Method | Status | How I checked it | Notes |
|---|---|---|---|---|---|---|
| Home | `/` | n/a | n/a | done | idk lol |
| Generate Lesson | `api/lessons/stream `| `/lessons/stream ` | POST | in progress | not yet | Teacher and Student modes |
| Save Lesson | `api/lessons/save` | `/lessons/save` | POST | done | tested in backend docs |
| View Saved Lesson | `api/lessons/:id` | `/lessons/{lesson_id}` | GET | done | tested in backend docs | When click on the link of a lesson, can view both teacher and student |
| Edit Lesson | `api/lessons/:id` | `/lessons/{lesson_id}` | PUT | in progress | not yet |
| Print Lesson | `api/lessons/:id/print` | `/lessons/:id/print` | GET | in progress | not yet | three print options for teacher version |
| History | `api/lessons/all` | `/lessons/all` | GET | in progress | not yet | Just a list of name of the lessons so no need to load all the lessons data |
| Delete One Lesson | `api/lessons/:id` | `/lessons/{lesson_id}` | DELETE | done | tested in backend docs | delete only the lesson, its activities and problem sets stay |
| Delete All Lessons | `api/lessons/clear` | `/lessons/clear` | DELETE | done | tested in backend docs | wipe out all lessons, but activities and problem sets stay |
| | | | | | | |
| Add One Problem | `api/problems/` | `/problems/` | POST | in progress | not yet | user can choose to place it in an existing problem set or a new set will be created automatically | 
| Create New Set of Problems | `api/set/problems/` | `/set/problems` | POST | in progress | not yet | this feature is with the Add One Problem feature |
| Browse Skills | `api/skills/` | `/skills/` | GET | in progress | not yet | should shown the name of the skill and not load all of them |
| View Problem Sets of One Skill | `api/skills/:skillId/problems` | `/skills/{skill_id}/problems` | GET | in progress | not yet |
| Display Problem Sets of Searched Skills | `api/skills/search` | `skills/search` | GET | in progress | not yet | results display list of problems that contain the searched skill(s) |


Status options: todo / in progress / done

## Solution validation

Currently checked problem types:
- Solving equations
- Solving inequalities
- Simplifying expressions
- Evaluating a given value
- Factoring
- Sorting and comparing numbers

Word problems are not checked.

## Data shapes

### GET /api/lessons/{id}
- Database: Lesson (backend/app/database/models.py)
- Sends back: Lesson (backend/app/models/lesson.py)
- Frontend type: Lesson (frontend/src/types/lesson.ts)
- Frontend function: getLesson(id) in api/lessons.ts

### POST /api/lessons/{id}/
- Sends in: lesson data
- Sends back: saved lesson with id + activities with id + problem_sets with id + problems with position

## Build order
- [x] Update all endpoints to fit the new models
- [ ] Add Validation feature
- [ ] PDF export route


## Questions / decisions
- Decide: How to edit problems/problem_sets?
- Decided: teacher and student views use the same route
- Not sure yet: should PDF be made by the backend or the browser?