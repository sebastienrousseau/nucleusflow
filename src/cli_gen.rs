// SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
// SPDX-License-Identifier: Apache-2.0 OR MIT

//! Build-time CLI manpage and shell completion generators derived from Clap.

// REUSE-IgnoreStart
use anyhow::{bail, Result};
use clap::{Arg, Command};
use std::fmt::Write as _;

/// Renders a roff manual page (`.1`) directly from the root `clap::Command`.
pub(crate) fn render_manpage(cmd: &Command) -> String {
    let version =
        cmd.get_version().unwrap_or(env!("CARGO_PKG_VERSION"));
    let about =
        cmd.get_about().map(ToString::to_string).unwrap_or_else(|| {
            "Static site generator written in Rust".to_string()
        });
    let mut out = String::new();
    let _ = writeln!(
        out,
        ".\\\" Generated from NucleusFlow CLI definition."
    );
    let _ = writeln!(
        out,
        ".\\\" SPDX-License-Identifier: Apache-2.0 OR MIT"
    );
    let _ = writeln!(
        out,
        ".TH NUCLEUSFLOW 1 \"2026\" \"NucleusFlow {version}\" \"User Commands\""
    );
    let _ = writeln!(
        out,
        ".SH NAME\nnucleusflow \\- {}",
        escape_roff(&about)
    );
    let _ = writeln!(
        out,
        ".SH SYNOPSIS\n.B nucleusflow\n[\\fIOPTIONS\\fR] \\fI<COMMAND>\\fR"
    );
    let _ = writeln!(
        out,
        ".SH DESCRIPTION\nNucleusFlow is a memory-safe static site generator \
         and content processing pipeline written in Rust."
    );
    write_man_options(&mut out, cmd);
    write_man_subcommands(&mut out, cmd);
    write_man_footer(&mut out);
    out
}

fn escape_roff(text: &str) -> String {
    text.replace('\\', "\\\\").replace('-', "\\-")
}

fn format_arg_flags(arg: &Arg) -> String {
    let mut parts = Vec::new();
    if let Some(s) = arg.get_short() {
        parts.push(format!("\\fB\\-{s}\\fR"));
    }
    if let Some(l) = arg.get_long() {
        parts.push(format!("\\fB\\-\\-{}\\fR", escape_roff(l)));
    }
    if parts.is_empty() {
        format!("\\fI<{}>\\fR", arg.get_id().as_str().to_uppercase())
    } else if arg.get_action().takes_values() {
        let val =
            arg.get_id().as_str().to_uppercase().replace('-', "_");
        format!("{} \\fI<{val}>\\fR", parts.join(", "))
    } else {
        parts.join(", ")
    }
}

fn write_man_options(out: &mut String, cmd: &Command) {
    let _ = writeln!(out, ".SH OPTIONS");
    for arg in cmd.get_arguments().filter(|a| !a.is_hide_set()) {
        let help =
            arg.get_help().map(ToString::to_string).unwrap_or_default();
        let _ = writeln!(
            out,
            ".TP\n{}\n{}",
            format_arg_flags(arg),
            escape_roff(&help)
        );
    }
    let _ = writeln!(
        out,
        ".TP\n\\fB\\-h\\fR, \\fB\\-\\-help\\fR\nPrint help."
    );
    let _ = writeln!(
        out,
        ".TP\n\\fB\\-V\\fR, \\fB\\-\\-version\\fR\nPrint version."
    );
}

fn write_man_subcommands(out: &mut String, cmd: &Command) {
    let _ = writeln!(out, ".SH COMMANDS");
    for sub in cmd.get_subcommands().filter(|s| !s.is_hide_set()) {
        let about = sub
            .get_about()
            .map(ToString::to_string)
            .unwrap_or_default();
        let _ = writeln!(
            out,
            ".TP\n\\fB{}\\fR\n{}\n.RS",
            escape_roff(sub.get_name()),
            escape_roff(&about)
        );
        for arg in sub.get_arguments().filter(|a| !a.is_hide_set()) {
            let help = arg
                .get_help()
                .map(ToString::to_string)
                .unwrap_or_default();
            let _ = writeln!(
                out,
                ".TP\n{}\n{}",
                format_arg_flags(arg),
                escape_roff(&help)
            );
        }
        let _ = writeln!(out, ".RE");
    }
}

fn write_man_footer(out: &mut String) {
    let _ = writeln!(
        out,
        ".SH EXAMPLES\n\
         .TP\nCreate a new site:\n.B nucleusflow new mysite \\-\\-template blog\n\
         .TP\nBuild static output:\n.B nucleusflow build \\-\\-minify\n\
         .TP\nServe built files:\n.B nucleusflow serve \\-\\-port 3000\n\
         .SH AUTHORS\nSebastien Rousseau <https://sebastienrousseau.com/>.\n\
         .SH REPORTING BUGS\nhttps://github.com/sebastienrousseau/nucleusflow/issues\n\
         .SH COPYRIGHT\nCopyright \\(co 2024\\-2026 Sebastien Rousseau. \
         Licensed under Apache\\-2.0 OR MIT."
    );
}

/// Renders shell completion script for `bash`, `zsh`, `fish`, or `powershell`.
pub(crate) fn render_completions(
    cmd: &Command,
    shell: &str,
) -> Result<String> {
    match shell {
        "bash" => Ok(render_bash(cmd)),
        "zsh" => Ok(render_zsh(cmd)),
        "fish" => Ok(render_fish(cmd)),
        "powershell" => Ok(render_powershell(cmd)),
        other => bail!(
            "Unsupported shell '{other}' (expected bash, zsh, fish, powershell)"
        ),
    }
}

fn collect_sub_flags(sub: &Command) -> Vec<String> {
    let mut flags = vec!["-h".to_string(), "--help".to_string()];
    for arg in sub.get_arguments().filter(|a| !a.is_hide_set()) {
        if let Some(s) = arg.get_short() {
            flags.push(format!("-{s}"));
        }
        if let Some(l) = arg.get_long() {
            flags.push(format!("--{l}"));
        }
    }
    flags
}

fn subcommand_names(cmd: &Command) -> Vec<String> {
    let mut names: Vec<String> = cmd
        .get_subcommands()
        .filter(|s| !s.is_hide_set())
        .map(|s| s.get_name().to_string())
        .collect();
    names.push("help".to_string());
    names
}

fn render_bash(cmd: &Command) -> String {
    let subs = subcommand_names(cmd).join(" ");
    let mut out = String::new();
    let _ = writeln!(
        out,
        "# bash completion for nucleusflow (generated)\n\
         # SPDX-License-Identifier: Apache-2.0 OR MIT\n\
         _nucleusflow() {{\n\
         \x20   local cur prev words cword\n\
         \x20   cur=\"${{COMP_WORDS[COMP_CWORD]}}\"\n\
         \x20   if [[ ${{COMP_CWORD}} -eq 1 ]]; then\n\
         \x20       COMPREPLY=( $(compgen -W \"{subs} -v --verbose -h --help -V --version\" -- \"$cur\") )\n\
         \x20       return 0\n\
         \x20   fi\n\
         \x20   case \"${{COMP_WORDS[1]}}\" in"
    );
    for sub in cmd.get_subcommands().filter(|s| !s.is_hide_set()) {
        let flags = collect_sub_flags(sub).join(" ");
        let _ = writeln!(
            out,
            "        {})\n            COMPREPLY=( $(compgen -W \"{flags}\" -- \"$cur\") )\n            ;;",
            sub.get_name()
        );
    }
    let _ = writeln!(
        out,
        "    esac\n}}\ncomplete -F _nucleusflow nucleusflow"
    );
    out
}

fn render_zsh(cmd: &Command) -> String {
    let mut out = String::from(
        "#compdef nucleusflow\n\
         # SPDX-License-Identifier: Apache-2.0 OR MIT\n\
         _nucleusflow() {\n\
         \x20   local -a commands\n\
         \x20   commands=(\n",
    );
    for sub in cmd.get_subcommands().filter(|s| !s.is_hide_set()) {
        let about = sub
            .get_about()
            .map(ToString::to_string)
            .unwrap_or_default()
            .replace('\'', "");
        let _ = writeln!(out, "        '{}:{about}'", sub.get_name());
    }
    let _ = writeln!(
        out,
        "        'help:Print help message'\n    )\n\
         \x20   if (( CURRENT == 2 )); then\n\
         \x20       _describe 'command' commands\n\
         \x20   else\n\
         \x20       _files\n\
         \x20   fi\n\
         }}\n_nucleusflow \"$@\""
    );
    out
}

fn render_fish(cmd: &Command) -> String {
    let mut out = String::from(
        "# fish completion for nucleusflow (generated)\n\
         # SPDX-License-Identifier: Apache-2.0 OR MIT\n\
         complete -c nucleusflow -s v -l verbose -d 'Enable verbose logging'\n\
         complete -c nucleusflow -s h -l help -d 'Print help'\n\
         complete -c nucleusflow -s V -l version -d 'Print version'\n",
    );
    for sub in cmd.get_subcommands().filter(|s| !s.is_hide_set()) {
        let name = sub.get_name();
        let about = sub
            .get_about()
            .map(ToString::to_string)
            .unwrap_or_default()
            .replace('\'', "");
        let _ = writeln!(
            out,
            "complete -c nucleusflow -n '__fish_use_subcommand' -a '{name}' -d '{about}'"
        );
        write_fish_sub_args(&mut out, name, sub);
    }
    out
}

fn write_fish_sub_args(
    out: &mut String,
    sub_name: &str,
    sub: &Command,
) {
    for arg in sub.get_arguments().filter(|a| !a.is_hide_set()) {
        let Some(long) = arg.get_long() else {
            continue;
        };
        let short_part = arg
            .get_short()
            .map(|s| format!("-s {s} "))
            .unwrap_or_default();
        let help = arg
            .get_help()
            .map(ToString::to_string)
            .unwrap_or_default()
            .replace('\'', "");
        let _ = writeln!(
            out,
            "complete -c nucleusflow -n '__fish_seen_subcommand_from {sub_name}' {short_part}-l {long} -d '{help}'"
        );
    }
}

fn render_powershell(cmd: &Command) -> String {
    let mut words = vec![
        "-v".to_string(),
        "--verbose".to_string(),
        "-h".to_string(),
        "--help".to_string(),
        "-V".to_string(),
        "--version".to_string(),
    ];
    words.extend(subcommand_names(cmd));
    let quoted = words
        .iter()
        .map(|w| format!("'{w}'"))
        .collect::<Vec<_>>()
        .join(", ");
    format!(
        "# PowerShell completion for nucleusflow (generated)\n\
         # SPDX-License-Identifier: Apache-2.0 OR MIT\n\
         Register-ArgumentCompleter -Native -CommandName nucleusflow -ScriptBlock {{\n\
         \x20   param($wordToComplete, $commandAst, $cursorPosition)\n\
         \x20   @({quoted}) | Where-Object {{ $_ -like \"$wordToComplete*\" }} | ForEach-Object {{\n\
         \x20       [System.Management.Automation.CompletionResult]::new($_, $_, 'ParameterValue', $_)\n\
         \x20   }}\n\
         }}\n"
    )
}
// REUSE-IgnoreEnd
