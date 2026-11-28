# Personal Notes MCP Server

A lightweight Model Context Protocol (MCP) server built with Python and
the official MCP Python SDK. It exposes personal-note operations as MCP
Tools and makes saved notes available as MCP Resources.

Notes are stored locally in a `notes.json` file, so data persists
between server runs without requiring a database.

## Features

### MCP Tools

  Tool            Description
  --------------- -----------------------------------------------------
  `create_note`   Create a note with a title and content
  `list_notes`    List all saved notes
  `get_note`      Retrieve a note by its ID
  `update_note`   Update the title and/or content of an existing note
  `delete_note`   Delete a note by its ID

### MCP Resources

  --------------------------------------------------------------------------
  Resource URI               Type                    Description
  -------------------------- ----------------------- -----------------------
  `notes://all`              Static Resource         Read all saved notes

  `notes://recent/{count}`   Resource Template       Read the most recent N
                                                     notes (1--100)

  `notes://{note_id}`        Resource Template       Read one note by ID
  --------------------------------------------------------------------------

## Tech Stack

-   Python
-   [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
    (`mcp`)
-   FastMCP
-   JSON file storage
-   STDIO transport
-   [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
    for local testing

## Project Structure

``` text
mcp-notes-server/
├── venv/                 # Python virtual environment (not committed)
├── server.py             # MCP server, tools, resources, and helpers
├── notes.json            # Local notes storage
├── requirements.txt      # Python dependencies
└── README.md
```

## Prerequisites

-   Python 3.10 or newer
-   Node.js compatible with the installed MCP Inspector version (Node.js
    24 LTS is a suitable choice)
-   npm (installed with Node.js)

## Setup

### 1. Clone the repository

``` bash
git clone https://github.com/<your-username>/mcp-notes-server.git
cd mcp-notes-server
```

Replace `<your-username>` with your GitHub username.

### 2. Create and activate a virtual environment

**Windows PowerShell:**

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, use:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

``` powershell
python -m pip install -r requirements.txt
```

### 4. Initialize the notes file

Create `notes.json` in the project root with this content:

``` json
[]
```

The server also creates an empty notes file if it does not exist.

## Run the MCP Server

The server uses STDIO transport. Start it with:

``` powershell
python server.py
```

A blank terminal is expected when the server starts through STDIO. The
process waits for MCP protocol messages; it does not provide a normal
command-line interface. Keep this terminal open if you are testing the
server manually.

When using MCP Inspector, let Inspector launch the server as described
below instead of running a second copy manually.

## Test with MCP Inspector

Open a separate PowerShell terminal and run:

``` powershell
npx -y @modelcontextprotocol/inspector
```

Open the local URL printed by Inspector.

Add a server using these settings:

-   **Transport:** STDIO
-   **Command:** Absolute path to this project's Python executable
-   **Arguments:** Absolute path to `server.py`

Example Windows paths:

``` text
Command:
G:\backend-ai\mcp-notes-server\venv\Scripts\python.exe

Arguments:
G:\backend-ai\mcp-notes-server\server.py
```

Use the paths for your own project location. Connect, then inspect the
Tools and Resources tabs.

## Example Tool Inputs

### Create a note

``` json
{
  "title": "Learning MCP",
  "content": "Built my first Personal Notes MCP Server."
}
```

### Get, update, or delete a note

These operations require the `note_id` returned by `create_note` or
shown by `list_notes`.

``` json
{
  "note_id": "YOUR_NOTE_ID"
}
```

For `update_note`, provide the ID and at least one non-empty field:

``` json
{
  "note_id": "YOUR_NOTE_ID",
  "title": "Updated title",
  "content": "Updated note content"
}
```

### Read a Resource

Use the Resources tab in MCP Inspector:

-   `notes://all`
-   `notes://recent/5`
-   `notes://YOUR_NOTE_ID`

## How It Works

``` text
MCP Host / Client (MCP Inspector)
              |
              | MCP messages over STDIO
              v
       Python MCP Server
          /         \
       Tools      Resources
          \         /
           JSON helpers
                |
                v
            notes.json
```

-   **Tools** expose operations that a client/model can invoke, such as
    creating, updating, listing, and deleting notes.
-   **Resources** expose data through resource URIs so a
    client/application can read it as context.
-   Both Tools and Resources reuse the same internal JSON storage helper
    functions.
-   **STDIO** carries MCP protocol messages between the client and
    server process.

## Storage and Limitations

This project uses a local JSON file to keep the implementation small and
easy to understand.

-   The JSON file is suitable for local learning and small single-user
    experiments.
-   It is not designed for concurrent writes from multiple processes.
-   There is no authentication, authorization, multi-user isolation, or
    database backup mechanism.
-   For a production application, consider a database, access control,
    concurrency-safe persistence, logging, and stronger error handling.

## Learning Goals

This project is intended to provide hands-on practice with:

-   MCP server initialization using FastMCP
-   Registering and discovering MCP Tools
-   Calling Tools through an MCP client
-   Registering static Resources and Resource Templates
-   Reading Resources through MCP
-   STDIO transport
-   Separating MCP-facing functions from internal helper functions
-   Persisting application data locally

## License

No license has been specified yet. Add a `LICENSE` file before
presenting this repository as open source.
