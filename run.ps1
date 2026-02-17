param(
    [ValidateSet("test", "test-e2e", "test-routing", "test-observability", "api")]
    [string]$Task = "test"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

if (-not $env:PYTHONPATH) {
    $env:PYTHONPATH = "code/src"
}

switch ($Task) {
    "test" {
        python -m pytest code/tests -q
        break
    }
    "test-e2e" {
        python -m pytest code/tests/test_end_to_end_workflow.py -q
        break
    }
    "test-routing" {
        python -m pytest code/tests/test_routing_service.py -q
        break
    }
    "test-observability" {
        python -m pytest code/tests/test_observability_service.py -q
        break
    }
    "api" {
        uvicorn api.app:app --reload
        break
    }
}
