// SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
// SPDX-License-Identifier: Apache-2.0 OR MIT

//! Embedded loopback HTTP preview server for NucleusFlow.

use anyhow::{Context, Result};
use log::{debug, info, warn};
use std::path::{Path, PathBuf};

const MIME_TABLE: &[(&str, &str)] = &[
    ("html", "text/html; charset=utf-8"),
    ("htm", "text/html; charset=utf-8"),
    ("css", "text/css; charset=utf-8"),
    ("js", "application/javascript"),
    ("json", "application/json"),
    ("png", "image/png"),
    ("jpg", "image/jpeg"),
    ("jpeg", "image/jpeg"),
    ("gif", "image/gif"),
    ("svg", "image/svg+xml"),
    ("ico", "image/x-icon"),
    ("txt", "text/plain; charset=utf-8"),
];

/// Starts the development server on `127.0.0.1:port`.
pub(crate) fn handle_serve(
    port: u16,
    watch: bool,
    dir: PathBuf,
) -> Result<()> {
    info!(
        "Starting development server on http://127.0.0.1:{} (watch mode: {})",
        port, watch
    );
    info!("Serving directory: {:?}", dir);

    if !dir.exists() {
        return Err(anyhow::anyhow!(
            "Directory does not exist: {:?}",
            dir
        ));
    }

    let listener = std::net::TcpListener::bind(("127.0.0.1", port))
        .context(format!("Failed to bind to 127.0.0.1:{}", port))?;

    info!("Server listening on http://127.0.0.1:{}/", port);

    for stream in listener.incoming() {
        match stream {
            Ok(stream) => {
                if let Err(e) = serve_connection(stream, &dir) {
                    debug!("Connection error: {}", e);
                }
            }
            Err(e) => {
                warn!("Incoming connection failed: {}", e);
            }
        }
    }

    Ok(())
}

/// Returns the Content-Type header value for a file extension.
fn mime_for_path(path: &Path) -> &'static str {
    let Some(ext) = path.extension().and_then(|s| s.to_str()) else {
        return "application/octet-stream";
    };
    MIME_TABLE
        .iter()
        .find(|(k, _)| k.eq_ignore_ascii_case(ext))
        .map_or("application/octet-stream", |(_, v)| *v)
}

/// Resolves an HTTP request target to a candidate filesystem path.
fn resolve_candidate(dir: &Path, raw_path: &str) -> PathBuf {
    let clean = raw_path.split('?').next().unwrap_or("/");
    let rel = clean.trim_start_matches('/');
    if rel.is_empty() || rel.ends_with('/') {
        return dir.join(rel).join("index.html");
    }
    let path = dir.join(rel);
    if path.is_dir() {
        path.join("index.html")
    } else {
        path
    }
}

/// Writes an HTTP/1.1 response header and body to `writer`.
fn write_http_response<W: std::io::Write>(
    mut writer: W,
    status: &str,
    content_type: &str,
    body: &[u8],
) -> std::io::Result<()> {
    let header = format!(
        "HTTP/1.1 {status}\r\nContent-Type: {content_type}\r\n\
         Content-Length: {}\r\nConnection: close\r\n\r\n",
        body.len()
    );
    writer.write_all(header.as_bytes())?;
    writer.write_all(body)?;
    writer.flush()
}

/// Serves an HTTP connection stream with file lookup and MIME dispatch.
pub(crate) fn serve_stream<R: std::io::BufRead, W: std::io::Write>(
    mut reader: R,
    mut writer: W,
    dir: &Path,
) -> std::io::Result<()> {
    let mut request_line = String::new();
    let _ = reader.read_line(&mut request_line)?;

    let parts: Vec<&str> = request_line.split_whitespace().collect();
    if parts.len() < 2 || parts[0] != "GET" {
        return writer.write_all(
            b"HTTP/1.1 405 Method Not Allowed\r\nContent-Length: 0\r\n\r\n",
        );
    }

    let candidate = resolve_candidate(dir, parts[1]);
    if candidate.is_file() {
        let content = std::fs::read(&candidate)?;
        write_http_response(
            writer,
            "200 OK",
            mime_for_path(&candidate),
            &content,
        )
    } else {
        write_http_response(
            writer,
            "404 Not Found",
            "text/html; charset=utf-8",
            b"<h1>404 Not Found</h1>",
        )
    }
}

/// Serves a single HTTP connection.
pub(crate) fn serve_connection(
    stream: std::net::TcpStream,
    dir: &Path,
) -> std::io::Result<()> {
    let writer = stream.try_clone()?;
    let reader = std::io::BufReader::new(stream);
    serve_stream(reader, writer, dir)
}
