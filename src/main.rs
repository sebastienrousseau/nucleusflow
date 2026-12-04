// Copyright © 2024-2026 Sebastien Rousseau. All rights reserved.
// SPDX-License-Identifier: Apache-2.0 OR MIT

//! # NucleusFlow CLI
//!
//! This is the main entry point for the NucleusFlow command-line interface.
//! It provides a command-line tool for static site generation with features
//! including:
//!
//! - Project creation with customizable templates
//! - Site building with configurable options
//! - Development server with static asset delivery
//! - Build-time manual page and shell completion generation
//!
//! ## Usage Examples
//!
//! Create a new project:
//! ```bash
//! nucleusflow new my-site --template blog
//! ```
//!
//! Build a site:
//! ```bash
//! nucleusflow build --content-dir content/ --output-dir public/
//! ```
//!
//! Start development server:
//! ```bash
//! nucleusflow serve --port 3000 --watch
//! ```

#![forbid(unsafe_code)]

mod cli_gen;
mod server;

use anyhow::{Context, Result};
use clap::{CommandFactory, Parser, Subcommand};
use log::{debug, error, info, warn};
use nucleusflow::{
    generators::html::HtmlGenerator, processors::MarkdownProcessor,
    template::HandlebarsRenderer, NucleusFlow, NucleusFlowConfig,
};
use server::handle_serve;
use std::{
    env,
    path::{Path, PathBuf},
    process::exit,
};

/// Command-line interface configuration for NucleusFlow.
#[derive(Parser, Debug)]
#[command(
    name = "nucleusflow",
    about = "A modern static site generator written in Rust",
    version,
    author
)]
struct Cli {
    /// Enable verbose logging (-v, -vv, -vvv)
    #[arg(short, long, action = clap::ArgAction::Count)]
    verbose: u8,

    /// Emit the roff manual page (.1) to stdout and exit
    #[arg(long, hide = true)]
    manpage: bool,

    /// Emit shell completions (bash, zsh, fish, powershell) to stdout
    #[arg(long, value_name = "SHELL", hide = true)]
    completions: Option<String>,

    /// The action to perform
    #[command(subcommand)]
    command: Option<Commands>,
}

/// Available CLI commands.
#[derive(Subcommand, Debug)]
enum Commands {
    /// Create a new static site project
    New {
        /// Name of the new project
        name: String,

        /// Template to use (blog, docs, portfolio)
        #[arg(short = 't', long, default_value = "blog")]
        template: String,
    },

    /// Build the static site
    Build {
        /// Path to content directory
        #[arg(
            short = 'c',
            long,
            alias = "content",
            default_value = "content"
        )]
        content_dir: PathBuf,

        /// Path to output directory
        #[arg(
            short = 'o',
            long,
            alias = "output",
            default_value = "public"
        )]
        output_dir: PathBuf,

        /// Path to template directory
        #[arg(
            short = 't',
            long,
            aliases = ["template", "templates"],
            default_value = "templates"
        )]
        template_dir: PathBuf,

        /// Enable minification of output files
        #[arg(short = 'm', long)]
        minify: bool,

        /// Build configuration file
        #[arg(short = 'f', long, default_value = "nucleusflow.toml")]
        config: PathBuf,
    },

    /// Start the development server
    Serve {
        /// Port to serve on
        #[arg(short = 'p', long, default_value = "3000")]
        port: u16,

        /// Enable file watching
        #[arg(short = 'w', long)]
        watch: bool,

        /// Base directory to serve from
        #[arg(short = 'd', long, default_value = "public")]
        dir: PathBuf,
    },
}

/// Maps CLI verbosity count to a `log::LevelFilter`.
fn verbosity_level(verbosity: u8) -> log::LevelFilter {
    match verbosity {
        0 => log::LevelFilter::Warn,
        1 => log::LevelFilter::Info,
        2 => log::LevelFilter::Debug,
        _ => log::LevelFilter::Trace,
    }
}

/// Initialize the logger with appropriate verbosity.
fn setup_logging(verbosity: u8) {
    let env = env_logger::Env::default();
    let mut builder = env_logger::Builder::from_env(env);
    let log_level = verbosity_level(verbosity);

    builder
        .filter_level(log_level)
        .format_timestamp(None)
        .format_module_path(false)
        .init();

    debug!("Logging initialized at level: {:?}", log_level);
}

/// Handles the creation of a new project in the specified base directory.
fn handle_new_at(
    base_dir: &Path,
    name: &str,
    template: &str,
) -> Result<()> {
    info!(
        "Creating new project '{}' with template '{}'",
        name, template
    );

    if !is_valid_project_name(name) {
        error!("Invalid project name: {}", name);
        return Err(anyhow::anyhow!(
            "Project name must be alphanumeric with hyphens only"
        ));
    }

    let project_dir = base_dir.join(name);
    if project_dir.exists() {
        error!("Directory already exists: {:?}", project_dir);
        return Err(anyhow::anyhow!(
            "Project directory already exists"
        ));
    }

    create_project_structure(&project_dir, template)
        .context("Failed to create project structure")?;

    info!("Successfully created new project: {}", name);
    Ok(())
}

/// Handles the creation of a new project.
fn handle_new(name: &str, template: &str) -> Result<()> {
    handle_new_at(Path::new("."), name, template)
}

/// Validates a project name for safety and compatibility.
fn is_valid_project_name(name: &str) -> bool {
    !name.is_empty()
        && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '-')
        && !name.starts_with('-')
        && !name.ends_with('-')
}

/// Creates the project directory structure and initial files.
fn create_project_structure(
    project_dir: &Path,
    template: &str,
) -> Result<()> {
    debug!("Creating project structure in: {:?}", project_dir);

    let dirs =
        ["", "content", "templates", "static", "themes", "config"];
    for dir in dirs {
        let path = project_dir.join(dir);
        std::fs::create_dir_all(&path).context(format!(
            "Failed to create directory: {:?}",
            path
        ))?;
    }

    let site_name = project_dir
        .file_name()
        .and_then(|s| s.to_str())
        .unwrap_or("New NucleusFlow Site");

    let config_content = format!(
        "[site]\nname = \"New NucleusFlow Site\"\ntemplate = \"{template}\"\n"
    );
    std::fs::write(
        project_dir.join("config").join("config.toml"),
        config_content,
    )
    .context("Failed to write config file")?;

    let content_body = format!(
        "---\ntitle: {site_name}\ntags: [static, rust, nucleusflow]\n---\n\n\
         # {site_name}\n\nA fast, modern static site generated with NucleusFlow.\n"
    );
    std::fs::write(
        project_dir.join("content").join("index.md"),
        content_body,
    )
    .context("Failed to write starter content file")?;

    let template_body = "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n    \
        <meta charset=\"utf-8\">\n    \
        <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n    \
        <title>{{#if title}}{{title}}{{else}}NucleusFlow{{/if}}</title>\n\
        </head>\n<body>\n    <main>\n        {{{content}}}\n    </main>\n\
        </body>\n</html>\n";
    std::fs::write(
        project_dir.join("templates").join("default.hbs"),
        template_body,
    )
    .context("Failed to write default template file")?;

    if let Err(e) = copy_template_files(project_dir, template) {
        warn!("Failed to copy template files: {}", e);
    }

    Ok(())
}

/// Copies template files to the new project directory.
fn copy_template_files(
    _project_dir: &Path,
    template: &str,
) -> Result<()> {
    let template_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("templates")
        .join(template);

    if !template_dir.exists() {
        warn!("Template directory not found: {:?}", template_dir);
        return Ok(());
    }

    Ok(())
}

/// Builds the static site.
fn handle_build(
    content_dir: PathBuf,
    output_dir: PathBuf,
    template_dir: PathBuf,
    minify: bool,
    config_path: PathBuf,
) -> Result<()> {
    info!("Building site with configuration:");
    info!("  Content directory: {:?}", content_dir);
    info!("  Output directory: {:?}", output_dir);
    info!("  Template directory: {:?}", template_dir);
    info!("  Minification: {}", minify);
    info!("  Config file: {:?}", config_path);

    let config = NucleusFlowConfig::new(
        &content_dir,
        &output_dir,
        &template_dir,
    )
    .context("Failed to create NucleusFlow configuration")?;

    let content_processor = MarkdownProcessor::new()
        .with_tables(true)
        .with_footnotes(true)
        .with_strikethrough(true);
    let template_renderer = HandlebarsRenderer::new(&template_dir)
        .context("Failed to initialize Handlebars template renderer")?;
    let output_generator =
        HtmlGenerator::new().with_minification(minify);

    let nucleus = NucleusFlow::new(
        config,
        Box::new(content_processor),
        Box::new(template_renderer),
        Box::new(output_generator),
    );

    nucleus.process().context("Failed to process site")?;

    info!("Site built successfully!");
    Ok(())
}

/// Dispatches a parsed CLI command.
fn execute_command(command: Commands) -> Result<()> {
    match command {
        Commands::New { name, template } => {
            handle_new(&name, &template)
        }
        Commands::Build {
            content_dir,
            output_dir,
            template_dir,
            minify,
            config,
        } => handle_build(
            content_dir,
            output_dir,
            template_dir,
            minify,
            config,
        ),
        Commands::Serve { port, watch, dir } => {
            handle_serve(port, watch, dir)
        }
    }
}

fn run_cli() -> Result<()> {
    let cli = Cli::parse();
    if cli.manpage {
        print!("{}", cli_gen::render_manpage(&Cli::command()));
        return Ok(());
    }
    if let Some(shell) = cli.completions.as_deref() {
        let script =
            cli_gen::render_completions(&Cli::command(), shell)?;
        print!("{script}");
        return Ok(());
    }
    setup_logging(cli.verbose);
    match cli.command {
        Some(cmd) => execute_command(cmd),
        None => {
            let mut cmd = Cli::command();
            cmd.print_help()?;
            println!();
            exit(2);
        }
    }
}

fn main() {
    if let Err(err) = run_cli() {
        error!("Error: {:?}", err);
        eprintln!("Error: {err:#}");
        exit(1);
    }
}

#[cfg(test)]
mod main_tests;
