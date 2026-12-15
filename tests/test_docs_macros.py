# SPDX-FileCopyrightText: 2012 Hynek Schlawack <hs@ox.cx>
#
# SPDX-License-Identifier: MIT

import enum

from unittest.mock import Mock, call

import click

from doc2dash import _docs_macros


class Color(enum.Enum):
    RED = "red"
    BLUE = "blue"


@click.command()
@click.argument("source")
@click.option("--name", "-n", help="Name the thing.")
@click.option("--force", "-f", is_flag=True, help="Overwrite the thing.")
@click.option("--shout/--whisper", help="Set the volume.")
@click.option("--destination", default=".", help="Where to put the thing.")
@click.option(
    "--color", type=Color, default=Color.RED, help="Paint the thing."
)
@click.option("--secret", hidden=True, help="Nobody knows about this.")
def sample(**kwargs):
    """
    Do a thing with SOURCE.
    """


SAMPLE_REFERENCE = """\
Do a thing with SOURCE.

**Usage:**

```text
sample [OPTIONS] SOURCE
```

**Options:**

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `--name`, `-n` | text | Name the thing. | None |
| `--force`, `-f` | boolean | Overwrite the thing. | `False` |
| `--shout` / `--whisper` | boolean | Set the volume. | `False` |
| `--destination` | text | Where to put the thing. | `.` |
| `--color` | Color | Paint the thing. | `red` |
| `--help` | boolean | Show this message and exit. | `False` |"""


def test_sample():
    """
    The reference has the help text, the usage line, and one table row for each
    visible option. Defaults look like the values that the command receives:
    None without a default, False for flags, and the value of enum members.
    Arguments and hidden options have no row.
    """
    assert SAMPLE_REFERENCE == _docs_macros.render_cli_reference(
        sample, "sample"
    )


def test_no_sentinels():
    """
    The reference for our own command line never shows the sentinel that Click
    uses internally for options without a default.
    """
    reference = _docs_macros.cli_reference()

    assert "doc2dash [OPTIONS] SOURCE" in reference
    assert "Sentinel" not in reference
    assert "UNSET" not in reference


def test_registers_cli_reference():
    """
    Zensical gets the reference for our command line as a macro, so cli.md can
    call it.
    """
    env = Mock(spec_set=["macro"])

    _docs_macros.define_env(env)

    assert [call(_docs_macros.cli_reference)] == env.macro.call_args_list
