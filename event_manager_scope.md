# Event Manager Module – Scope Document

## Assigned Role

Event Manager (Organizer)

## Responsibility

Develop only the Event Manager flow for the Event Management System.

## Included Features

* Create event (Draft)
* Edit event details
* Publish event
* View own events
* Manage event sessions
* View & approve/reject registrations
* View attendance report
* Close event

## Excluded Features

* Admin approval logic
* User authentication
* Payment system
* Certificate generation

## Tech Stack

* FastAPI
* Async SQLAlchemy
* PostgreSQL
* JWT-based RBAC
