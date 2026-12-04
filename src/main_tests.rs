// SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
// SPDX-License-Identifier: Apache-2.0 OR MIT

use super::*;
use crate::server::{serve_connection, serve_stream};
use clap::CommandFactory;
use std::sync::Once;
use tempfile::TempDir;

static INIT: Once = Once::new();

fn init_test_logger() {
    INIT.call_once(|| {
        env_logger::Builder::new()
            .filter_level(log::LevelFilter::Debug)
            .is_test(true)
            .init();
    });
}

#[test]
fn test_project_name_validation() {
    assert!(is_valid_project_name("my-project"));
    assert!(is_valid_project_name("project123"));
    assert!(!is_valid_project_name(""));
    assert!(!is_valid_project_name("-project"));
    assert!(!is_valid_project_name("project-"));
    assert!(!is_valid_project_name("project!"));
}

#[test]
fn test_project_creation() -> Result<()> {
    init_test_logger();

    let temp_dir = TempDir::new()?;
    let project_path = temp_dir.path().join("test-project");
    create_project_structure(&project_path, "blog")?;

    let expected_dirs =
        ["", "content", "templates", "static", "themes", "config"];
    for dir in expected_dirs {
        assert!(
            project_path.join(dir).exists(),
            "Directory {dir} does not exist"
        );
    }

    let config_path = project_path.join("config/config.toml");
    assert!(config_path.exists(), "Config file does not exist");
    let read_config = std::fs::read_to_string(config_path)?;
    assert!(read_config.contains("template = \"blog\""));
    Ok(())
}

#[test]
fn test_logging_setup() {
    let test_cases = [
        (0, log::LevelFilter::Warn),
        (1, log::LevelFilter::Info),
        (2, log::LevelFilter::Debug),
        (3, log::LevelFilter::Trace),
    ];
    for (verbosity, expected_level) in test_cases {
        assert_eq!(verbosity_level(verbosity), expected_level);
    }
}

#[test]
fn test_build_site_integration() -> Result<()> {
    init_test_logger();

    let temp_dir = TempDir::new()?;
    let project_path = temp_dir.path().join("integration-site");
    create_project_structure(&project_path, "blog")?;

    let content_dir = project_path.join("content");
    let output_dir = project_path.join("public");
    let template_dir = project_path.join("templates");
    let config_path = project_path.join("config/config.toml");

    handle_build(
        content_dir,
        output_dir.clone(),
        template_dir,
        false,
        config_path,
    )?;

    let output_file = output_dir.join("index.html");
    assert!(output_file.exists());
    let html = std::fs::read_to_string(output_file)?;
    assert!(html.contains("<!DOCTYPE html>"));
    assert!(html.contains("integration-site"));
    Ok(())
}

#[test]
fn test_handle_new_invalid_name() -> Result<()> {
    let temp_dir = TempDir::new()?;
    assert!(handle_new_at(temp_dir.path(), "-invalid", "blog").is_err());
    assert!(handle_new_at(temp_dir.path(), "invalid!", "blog").is_err());
    assert!(handle_new_at(temp_dir.path(), "", "blog").is_err());
    assert!(handle_new("-invalid", "blog").is_err());
    Ok(())
}

#[test]
fn test_handle_new_collision() -> Result<()> {
    let temp_dir = TempDir::new()?;
    let site_path = temp_dir.path().join("my-site");
    std::fs::create_dir_all(&site_path)?;
    let err = handle_new_at(temp_dir.path(), "my-site", "blog");
    assert!(err.is_err());
    assert!(err
        .unwrap_err()
        .to_string()
        .contains("Project directory already exists"));
    Ok(())
}

#[test]
fn test_handle_new_success() -> Result<()> {
    let temp_dir = TempDir::new()?;
    assert!(
        handle_new_at(temp_dir.path(), "awesome-site", "blog").is_ok()
    );
    assert!(temp_dir
        .path()
        .join("awesome-site/content/index.md")
        .exists());
    assert!(temp_dir
        .path()
        .join("awesome-site/templates/default.hbs")
        .exists());
    Ok(())
}

#[test]
fn test_copy_template_files_missing() -> Result<()> {
    let temp_dir = TempDir::new()?;
    assert!(copy_template_files(
        temp_dir.path(),
        "nonexistent-template-123"
    )
    .is_ok());
    Ok(())
}

#[test]
fn test_handle_build_minify_and_missing_content() -> Result<()> {
    init_test_logger();

    let temp_dir = TempDir::new()?;
    let project_path = temp_dir.path().join("minified-site");
    create_project_structure(&project_path, "blog")?;

    let content_dir = project_path.join("content");
    let output_dir = project_path.join("public");
    let template_dir = project_path.join("templates");
    let config_path = project_path.join("config/config.toml");

    handle_build(
        content_dir,
        output_dir.clone(),
        template_dir.clone(),
        true,
        config_path.clone(),
    )?;

    let output_file = output_dir.join("index.html");
    assert!(output_file.exists());
    let html = std::fs::read_to_string(&output_file)?;
    assert!(html.to_lowercase().contains("<!doctype html>"));

    let missing_content = temp_dir.path().join("does_not_exist");
    assert!(handle_build(
        missing_content,
        output_dir,
        template_dir,
        false,
        config_path
    )
    .is_err());

    Ok(())
}

#[test]
fn test_handle_serve_missing_dir() {
    let missing_dir =
        PathBuf::from("/nonexistent/directory/path/for/test");
    assert!(handle_serve(9999, false, missing_dir).is_err());
}

#[test]
fn test_serve_stream_methods_and_mimes() -> Result<()> {
    let temp_dir = TempDir::new()?;
    let doc_root = temp_dir.path();
    std::fs::write(doc_root.join("index.html"), "<h1>Home</h1>")?;
    std::fs::write(doc_root.join("style.css"), "body { margin: 0; }")?;
    std::fs::write(doc_root.join("app.js"), "console.log('hi');")?;
    std::fs::write(doc_root.join("data.json"), "{\"key\": \"val\"}")?;
    std::fs::write(doc_root.join("image.svg"), "<svg></svg>")?;
    std::fs::write(doc_root.join("photo.jpg"), "fake-jpeg")?;
    std::fs::write(doc_root.join("image.png"), "fake-png")?;
    std::fs::write(doc_root.join("anim.gif"), "fake-gif")?;
    std::fs::write(doc_root.join("icon.ico"), "fake-ico")?;
    std::fs::write(doc_root.join("note.txt"), "hello world")?;
    std::fs::write(doc_root.join("data.bin"), b"\x00\x01\x02")?;

    let sub_dir = doc_root.join("nested");
    std::fs::create_dir_all(&sub_dir)?;
    std::fs::write(sub_dir.join("index.html"), "<h2>Nested</h2>")?;

    let run_req = |req: &str| -> String {
        let mut reader = std::io::Cursor::new(req.as_bytes());
        let mut writer = Vec::new();
        serve_stream(&mut reader, &mut writer, doc_root).unwrap();
        String::from_utf8_lossy(&writer).into_owned()
    };

    let cases = [
        ("GET / HTTP/1.1\r\n\r\n", "text/html; charset=utf-8"),
        ("GET /style.css HTTP/1.1\r\n\r\n", "text/css; charset=utf-8"),
        ("GET /app.js HTTP/1.1\r\n\r\n", "application/javascript"),
        ("GET /data.json HTTP/1.1\r\n\r\n", "application/json"),
        ("GET /image.svg HTTP/1.1\r\n\r\n", "image/svg+xml"),
        ("GET /photo.jpg HTTP/1.1\r\n\r\n", "image/jpeg"),
        ("GET /image.png HTTP/1.1\r\n\r\n", "image/png"),
        ("GET /anim.gif HTTP/1.1\r\n\r\n", "image/gif"),
        ("GET /icon.ico HTTP/1.1\r\n\r\n", "image/x-icon"),
        (
            "GET /note.txt HTTP/1.1\r\n\r\n",
            "text/plain; charset=utf-8",
        ),
        ("GET /data.bin HTTP/1.1\r\n\r\n", "application/octet-stream"),
    ];
    for (req, mime) in cases {
        let res = run_req(req);
        assert!(res.starts_with("HTTP/1.1 200 OK"));
        assert!(res.contains(&format!("Content-Type: {mime}")));
    }

    assert!(run_req("GET /nested/ HTTP/1.1\r\n\r\n")
        .contains("<h2>Nested</h2>"));
    assert!(run_req("GET /nested HTTP/1.1\r\n\r\n")
        .contains("<h2>Nested</h2>"));
    assert!(run_req("GET /missing.html HTTP/1.1\r\n\r\n")
        .starts_with("HTTP/1.1 404 Not Found"));
    assert!(run_req("POST /index.html HTTP/1.1\r\n\r\n")
        .starts_with("HTTP/1.1 405 Method Not Allowed"));
    assert!(run_req("MALFORMED\r\n")
        .starts_with("HTTP/1.1 405 Method Not Allowed"));

    Ok(())
}

#[test]
fn test_serve_connection_loopback() -> Result<()> {
    use std::io::{Read, Write};

    let temp_dir = TempDir::new()?;
    let doc_root = temp_dir.path().to_path_buf();
    std::fs::write(
        doc_root.join("index.html"),
        "<h1>Loopback OK</h1>",
    )?;

    let listener = match std::net::TcpListener::bind(("127.0.0.1", 0)) {
        Ok(l) => l,
        Err(e)
            if e.kind() == std::io::ErrorKind::PermissionDenied
                || e.raw_os_error() == Some(1) =>
        {
            return Ok(());
        }
        Err(e) => return Err(e.into()),
    };
    let addr = listener.local_addr()?;

    let handle = std::thread::spawn(move || {
        if let Ok((stream, _)) = listener.accept() {
            let _ = serve_connection(stream, &doc_root);
        }
    });

    let mut client = match std::net::TcpStream::connect(addr) {
        Ok(c) => c,
        Err(e)
            if e.kind() == std::io::ErrorKind::PermissionDenied
                || e.raw_os_error() == Some(1) =>
        {
            return Ok(());
        }
        Err(e) => return Err(e.into()),
    };
    client.write_all(b"GET / HTTP/1.1\r\n\r\n")?;
    let mut response = String::new();
    let _ = client.read_to_string(&mut response)?;
    handle
        .join()
        .map_err(|_| anyhow::anyhow!("Thread join failed"))?;

    assert!(response.starts_with("HTTP/1.1 200 OK"));
    assert!(response.contains("<h1>Loopback OK</h1>"));
    Ok(())
}

#[test]
fn test_execute_command() -> Result<()> {
    let temp_dir = TempDir::new()?;
    let project_dir = temp_dir.path().join("cmd-site");
    create_project_structure(&project_dir, "blog")?;

    let build_cmd = Commands::Build {
        content_dir: project_dir.join("content"),
        output_dir: project_dir.join("public"),
        template_dir: project_dir.join("templates"),
        minify: false,
        config: project_dir.join("config/config.toml"),
    };
    assert!(execute_command(build_cmd).is_ok());

    let new_err = Commands::New {
        name: "-invalid".to_string(),
        template: "blog".to_string(),
    };
    assert!(execute_command(new_err).is_err());

    let serve_err = Commands::Serve {
        port: 19999,
        watch: false,
        dir: PathBuf::from("/nonexistent/for/cli/test"),
    };
    assert!(execute_command(serve_err).is_err());

    Ok(())
}

#[test]
fn test_manpage_and_completions_generation() -> Result<()> {
    let cmd = Cli::command();
    let man = cli_gen::render_manpage(&cmd);
    assert!(man.contains(".TH NUCLEUSFLOW 1"));
    assert!(man.contains("\\fBnew\\fR"));
    assert!(man.contains("\\fBbuild\\fR"));
    assert!(man.contains("\\fBserve\\fR"));
    assert!(man.contains("\\-\\-content\\-dir"));

    for shell in ["bash", "zsh", "fish", "powershell"] {
        let comp = cli_gen::render_completions(&cmd, shell)?;
        assert!(comp.contains("nucleusflow"));
        assert!(comp.contains("build"));
    }
    assert!(cli_gen::render_completions(&cmd, "tcsh").is_err());

    let parsed = Cli::try_parse_from([
        "nucleusflow",
        "build",
        "--content",
        "content",
        "--templates",
        "templates",
        "--output",
        "public",
    ])?;
    assert!(matches!(parsed.command, Some(Commands::Build { .. })));

    Ok(())
}
