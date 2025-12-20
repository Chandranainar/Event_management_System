graph TD
    %% Nodes
    Start([Start])
    Login[Admin Login]
    Home[Home Page]
    
    %% Dashboard Branch
    Dash[Admin Dashboard]
    Stats[System Overview<br/>(View Total Users, Managers, & Events)]
    Manage[Role Management<br/>(Change User/Manager Roles)]
    Approve[Request Approvals<br/>(Process User Requests to become Managers)]
    
    %% Event Branch
    ViewEvent[View Events List]
    Details[Event Details]
    Remove[Delete Event]
    Notify[Notify Event Manager]

    %% Connections
    Start --> Login
    Login --> Home
    Home --> Dash
    Home --> ViewEvent
    
    %% Dashboard Flow
    Dash -.-> Stats
    Dash --> Manage
    Dash --> Approve
    
    %% Event Flow
    ViewEvent --> Details
    Details --> Remove
    Remove --> Notify

    %% Styling
    classDef main fill:#f9f,stroke:#333,stroke-width:2px;
    classDef sub fill:#bbf,stroke:#333,stroke-width:1px;
    class Login,Home,Dash,ViewEvent main;
    class Stats,Manage,Approve,Details,Remove,Notify sub;