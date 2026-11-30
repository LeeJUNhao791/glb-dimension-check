# Ribbed bracket export checks

RB-001 Rev A is this project's self-authored L-bracket with a reinforcing rib
and an 8 mm through-bore. Its CAD X/Y/Z spans are **57 × 29 × 35 mm**, with
**±0.15 mm per axis** in [expected.json](expected.json). The STL is CAD Z-up
in millimetres; the preview GLB is Y-up in metres. MeshAssert maps GLB X/Z/Y
spans to CAD X/Y/Z. The existing GLB checker CI remains unchanged.

The [pull request workflow](../../.github/workflows/ribbed-bracket.yml) adds:

- **Ribbed bracket dimensions**: both actual exports must meet this contract.
- **Ribbed bracket topology**: the actual `ribbed_bracket.stl` must exit 0;
  its JSON and SVG are uploaded even when the screen fails. Findings (exit 1),
  invalid input (exit 2), missing tools and crashes fail the check.
- Controlled tests run after the actual export passes. They require the complete
  STL to return `0/edge_closed_candidate` and the open control to return
  `1/findings`, both with parseable SVGs. Invalid input, a missing CLI and a
  crashing CLI must not be accepted as the expected finding. These expected
  failures are asserted inside tests, so normal pull requests remain green.

Download `ribbed-bracket-topology` and `ribbed-bracket-dimensions` from the
workflow run's Artifacts section. No branch protection settings are changed.

## Reproduce locally

Use Python 3.11+ and Node.js 22+. From this repository root, check out the
published MeshAssert `v0.3.0-preview.1` source at its immutable commit:

```sh
git clone https://github.com/LeeJUNhao791/meshassert.git meshassert-cli
git -C meshassert-cli checkout --detach 09c2a31034f94312d109a2c1a7719099c5c1a7da
python -B meshassert-cli/meshassert.py --expect examples/meshassert-ribbed-bracket/expected.json --stl examples/meshassert-ribbed-bracket/ribbed_bracket.stl --stl-unit mm --glb examples/meshassert-ribbed-bracket/ribbed_bracket.glb
python -B examples/meshassert-ribbed-bracket/test_topology_gate.py meshassert-cli topology-control-reports
```

Use a new output directory each time: SVG creation intentionally refuses
existing paths. The tests also verify that the open control differs only by
removal of zero-based source triangle 0 and the binary STL count update.
It has 1043 triangles and exactly three boundary edges; the complete export
has 1044 triangles and none. Both retain the same 57 × 29 × 35 mm spans.

To run the actual gate directly, use a new SVG output path:

```sh
python -B meshassert-cli/topology_cli.py --stl examples/meshassert-ribbed-bracket/ribbed_bracket.stl --stl-unit mm --svg complete.svg
python -B meshassert-cli/topology_cli.py --stl examples/meshassert-ribbed-bracket/ribbed_bracket_open.stl --stl-unit mm --svg open-face.svg
```

The second command intentionally exits 1 and still writes the SVG. Replacing
the actual STL with that open control makes the topology workflow job fail
while the dimension contract still passes. This is a controlled missing
triangle, not automatic repair or a new CAD design.

The screen reports exact-coordinate edge incidence, with at most 20 findings
per category in its JSON/SVG. `edge_closed_candidate` does not certify
manifoldness, watertightness, printability or manufacturing acceptance.
Self-intersections, vertex links, orientation, shell overlap and volume remain
untested. See the [pinned topology contract](https://github.com/LeeJUNhao791/meshassert/blob/09c2a31034f94312d109a2c1a7719099c5c1a7da/docs/topology.md).

## Public source and provenance

The nominal [STL](ribbed_bracket.stl), [GLB](ribbed_bracket.glb),
[CAD source](ribbed_bracket.py) and contract are copied byte-for-byte from
this repository's public [original verification commit](https://github.com/LeeJUNhao791/glb-dimension-check/tree/4b957e835e8285912211c14a5cb0deccfc616d8f/examples/meshassert-ribbed-bracket/fixtures).
They remain covered by this repository's [MIT license](../../LICENSE).
[provenance.json](provenance.json) records original paths, immutable source
commit, SHA-256 hashes and the open control's derivation. Protected
`verification/*` branches are not merged or modified. No private CAD or
additional runtime dependencies are used.
