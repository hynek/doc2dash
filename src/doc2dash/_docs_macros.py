# SPDX-FileCopyrightText: 2012 Hynek Schlawack <hs@ox.cx>
#
# SPDX-License-Identifier: MIT

"""
Macros for our documentation.

Zensical's macros plugin imports this module and calls `define_env`. The
module is part of the package so that the documentation build and the tests
import it from the installed doc2dash.
"""

from __future__ import annotations

import enum
import inspect

from typing import Any

import click

from .__main__ import main


def define_env(env: Any) -> None:
    """
    Register our macros with Zensical.
    """
    env.macro(cli_reference)


def cli_reference() -> str:
    """
    Render the reference for the command line of doc2dash.
    """
    return render_cli_reference(main, "doc2dash")


def render_cli_reference(command: click.Command, prog_name: str) -> str:
    """
    Render the help text, the usage line, and the options of *command* as
    Markdown.

    The data comes from Click's introspection API, so defaults are the values
    that the command receives when an option is not passed.
    """
    ctx = click.Context(command, info_name=prog_name)
    info = command.to_info_dict(ctx)
    usage = " ".join([ctx.command_path, *command.collect_usage_pieces(ctx)])

    lines = [
        inspect.cleandoc(info["help"]),
        "",
        "**Usage:**",
        "",
        "```text",
        usage,
        "```",
        "",
        "**Options:**",
        "",
        "| Name | Type | Description | Default |",
        "| --- | --- | --- | --- |",
    ]
    lines.extend(
        _render_option(param)
        for param in info["params"]
        if param["param_type_name"] == "option" and not param["hidden"]
    )

    return "\n".join(lines)


def _render_option(option: dict[str, Any]) -> str:
    """
    Render the table row for *option*.
    """
    names = _render_names(option["opts"])
    if option["secondary_opts"]:
        names += f" / {_render_names(option['secondary_opts'])}"

    return (
        f"| {names} | {option['type']['name']} | {option['help']} "
        f"| {_render_default(option['default'])} |"
    )


def _render_names(names: list[str]) -> str:
    """
    Render the option *names* as a list of inline code.
    """
    return ", ".join(f"`{name}`" for name in names)


def _render_default(default: object) -> str:
    """
    Render the *default* of an option.

    Enum members are shown by value, because that is what users pass on the
    command line.
    """
    if default is None:
        return "None"

    if isinstance(default, enum.Enum):
        default = default.value

    return f"`{default}`"
