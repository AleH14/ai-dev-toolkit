# Interface Contract: CLI Entrypoint (`ai`)

**Component**: `ai_dev_toolkit.cli`  
**Specification**: SPEC-002  
**Version**: `1.0.0`  

---

## 1. Global Command Synopsis

```text
Usage: ai [OPTIONS] COMMAND [ARGS]...

Options:
  -V, --version     Show version and exit.
  --json            Output machine-readable JSON where supported.
  -q, --quiet       Suppress informational console output.
  -v, --verbose     Enable verbose diagnostic output.
  --help, -h        Show this help message and exit.

Commands:
  doctor  Inspect host environment and tool readiness.
  init    Initialize a repository with AI Dev Toolkit standards.
  sync    Synchronize canonical rules and templates with project.
  list    List available profiles, rules, skills, and agents.
```

---

## 2. Command Details & Signatures

### 2.1 Root Command & Flags

| Flag | Type | Default | Description | Exit Code |
|:---|:---|:---|:---|:---:|
| `--version`, `-V` | Boolean | `False` | Print version and system architecture | `0` |
| `--json` | Boolean | `False` | Render output as JSON | N/A |
| `--quiet`, `-q` | Boolean | `False` | Mute standard output | N/A |
| `--verbose`, `-v` | Boolean | `False` | Enable debug logs | N/A |
| `--help`, `-h` | Boolean | `False` | Print help screen | `0` |

#### Version JSON Payload (`ai --version --json`)
```json
{
  "name": "ai-dev-toolkit",
  "version": "0.1.0",
  "python_version": "3.11.2",
  "platform": "Linux",
  "architecture": "aarch64"
}
```

---

## 3. Registered Sub-Command Stubs

In SPEC-002, the following sub-commands are registered as stub routers with complete argument declarations:

### 3.1 `ai doctor [TOOL_NAME]`
- **Options**: `--strict`, `--json`
- **Stub Behavior**: Prints stub notice: `"ai doctor stub: tool inspection engine implemented in SPEC-003"`.
- **Exit Code**: `0`.

### 3.2 `ai init [TARGET_DIR]`
- **Options**: `--profile, -p`, `--agent, -a`, `--force, -f`, `--dry-run`, `--json`
- **Stub Behavior**: Prints stub notice: `"ai init stub: project initialization lifecycle implemented in SPEC-006"`.
- **Exit Code**: `0`.

### 3.3 `ai sync [TARGET_DIR]`
- **Options**: `--dry-run`, `--check`, `--json`
- **Stub Behavior**: Prints stub notice: `"ai sync stub: synchronization engine implemented in SPEC-007"`.
- **Exit Code**: `0`.

### 3.4 `ai list {profiles|rules|skills|agents}`
- **Options**: `--json`
- **Stub Behavior**: Prints stub notice: `"ai list stub: registry listing implemented in SPEC-004"`.
- **Exit Code**: `0`.

---

## 4. Exit Code Contract

- `0`: Success (including `--help` and `--version`).
- `1`: General runtime exception / unhandled error.
- `2`: Invalid argument, unrecognized option, or missing required parameter.
- `130`: Keyboard interrupt / SIGINT.

