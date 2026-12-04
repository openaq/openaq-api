import compileall
import platform
import py_compile
import shutil
import subprocess
import sys
from os import environ
from pathlib import Path

from aws_cdk import aws_lambda

ROOT = Path(__file__).resolve().parents[2]


def dictstr(item):
    return item[0], str(item[1])


def stringify_settings(data: dict):
    return dict(map(dictstr, data.model_dump(exclude_unset=True).items()))


def _host_arch() -> str:
    return "aarch64" if platform.machine().lower() in ("arm64", "aarch64") else "x86_64"


runtime = aws_lambda.Runtime.PYTHON_3_14
PYTHON_VERSION = "3.14"


def create_dependencies_layer(
    self,
    env_name: str,
    function_name: str,
    architecture: aws_lambda.Architecture = aws_lambda.Architecture.ARM_64,
) -> aws_lambda.LayerVersion:
    arch = {"arm64": "aarch64", "x86_64": "x86_64"}[architecture.name]
    output_dir = ROOT / ".build" / f"{function_name}-{arch}"
    target = output_dir / "python"
    layer_id = f"openaq-{function_name}-{env_name}-dependencies"

    if not environ.get("SKIP_BUILD"):
        print(f"Building {layer_id} ({arch}) into {output_dir}")
        shutil.rmtree(output_dir, ignore_errors=True)
        target.mkdir(parents=True)

        function_dir = ROOT / function_name
        requirements = function_dir / "requirements.txt"
        subprocess.run(
            [
                "poetry",
                "export",
                "--only",
                "main",
                "--without-hashes",
                "-o",
                str(requirements),
            ],
            cwd=function_dir,
            check=True,
        )

        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "-q",
                "-r",
                str(requirements),
                "--target",
                str(target),
                "--platform",
                f"manylinux2014_{arch}",
                "--platform",
                f"manylinux_2_28_{arch}",
                "--implementation",
                "cp",
                "--python-version",
                PYTHON_VERSION,
                "--only-binary=:all:",
            ],
            check=True,
        )

        for pattern in ("__pycache__", "tests", "*.dist-info"):
            for d in target.rglob(pattern):
                if d.is_dir():
                    shutil.rmtree(d, ignore_errors=True)

        if (
            platform.system() == "Linux"
            and _host_arch() == arch
            and shutil.which("strip")
        ):
            for so in target.rglob("*.so"):
                subprocess.run(["strip", "--strip-unneeded", str(so)], check=False)

        # prcompile to pyc for cold start https://dev.to/aws-builders/reducing-aws-lambda-cold-starts-3eea
        compileall.compile_dir(
            target,
            quiet=1,
            invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH,
        )

    return aws_lambda.LayerVersion(
        self,
        layer_id,
        code=aws_lambda.Code.from_asset(str(output_dir)),
        compatible_architectures=[architecture],
        compatible_runtimes=[runtime],
    )
