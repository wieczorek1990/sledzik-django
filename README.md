# Śledzik

Tenants have multiple owners. The admin provides an owners selector, and the
tenant API accepts an `owners` list of user IDs. Creation always includes the
requesting user; existing owners can update the list, which cannot be empty.
All owners share access to the tenant's projects, funnels, actions, and statistics.

Actions have an `order` field within each funnel. Lower values appear first;
ties use the action ID. Existing actions default to 0, preserving their ID order.
Edit the sequence in the funnel admin's action rows, the action list, or the
action API (`PATCH /api/actions/<id>/` with `{"order": 10}`). The sample chooser
and funnel chart follow this sequence. Statistics include an `action_order`
array so clients can preserve ordering even for action names containing numbers.

The dashboard's Total visits counter sums recorded action hits across all tenants
owned by the signed-in user. It refreshes every 30 seconds while the page is
visible. `GET /api/visits/` returns `{"visits": 123}` and requires a user auth token.
This measures action hits, including repeat hits, rather than separate page loads.

See the [browser integration guide](docs/integration.md) for setup with
`extension.js` and `sample.js`, client methods, token handling, and troubleshooting.

Anonymous registration: `POST /api/register/anonymous/` with an empty JSON body
(`{}`). Returns HTTP 201 with `token`, `username`, and `id`. The generated user
has no usable password. Use the token in the `Authorization: Token <token>` header.

The sample loads its action chooser with `POST /api/actions/for-token/`, sending
`{"token": "<tenant token>"}`. The endpoint returns only that tenant's actions.
Its behavior lives in `templates/sample.js`, served at `/sample.js`, and uses
`window.Śledzik` from `extension.js` to authorize, send hits, and log out.

`GET /api/funnels/<id>/statistics/` returns each action's total hit count in
`result` and an `action_order` array so clients can preserve the funnel's order.
The dashboard uses this response to render the Actions Funnel.

### Installing Go

The project requires Go. Install it using one of the following methods:

**macOS (Homebrew):**
```bash
brew install go
```

**Linux (official installer):**
```bash
wget https://go.dev/dl/go1.22.0.linux-amd64.tar.gz
sudo tar -C /usr/local -xzf go1.22.0.linux-amd64.tar.gz
export PATH=$PATH:/usr/local/go/bin
```

**Windows:** Download the MSI installer from [go.dev/dl](https://go.dev/dl/).

Verify the installation:
```bash
go version
```

### Installing Rust

The project requires Rust. Install it using `rustup` (the recommended method):

**macOS / Linux:**
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```
Follow the interactive prompts (option 1 is the default recommended setup). After installation, reload your shell:
```bash
source "$HOME/.cargo/env"
```

**Windows:** Download and run the installer from [https://www.rust-lang.org/tools/install](https://www.rust-lang.org/tools/install).

Verify the installation:
```bash
rustc --version
cargo --version
```

Hosts append (`/etc/hosts`):

```
127.0.0.1 sledzik.soiree.tech
```

On `/etc/hosts` changed.
```
http://sledzik.soiree.tech/admin/
http://sledzik.soiree.tech/sample/
http://sledzik.soiree.tech/extension/
http://sledzik.soiree.tech/
```
