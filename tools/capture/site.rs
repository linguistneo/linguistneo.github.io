//! Headless capture driver in a temporary copy of LingSheets.
//! Commands select sample workbooks, initialize a panel, or deliver egui input.
use super::*;
use serde_json::{Value, json};
use std::collections::HashMap;
use std::io::BufRead;

fn fresh(theme: usize) -> Result<App> {
    let mut a = App::new(&Context::default(), None)?;
    a.prefs = Prefs::default();
    a.prefs.theme = theme;
    a.prefs.tutorial_seen = true;
    appearance::colors(&a.prefs);
    a.prefs.apply(&a.ctx);
    set_style(&a.ctx);
    a.panel = Panel::None;
    a.sharing.ip = "127.0.0.1".into();
    a.book = toy_data::practice_book(757)?;
    a.path = Some("Vowels.lsheet".into());
    a.book.track()?;
    a.reset();
    Ok(a)
}
fn recipe(a: &mut App) {
    a.book.record(Op::Sort(vec![0], false, true));
    a.book.record(Op::Model(Spec {
        mode: 3,
        x: "C".into(),
        y: "D".into(),
        header: true,
        ..Default::default()
    }));
    a.book
        .record(Op::Filter("[stress] = \"primary\"".into(), true, false));
    a.book.record(Op::Graph {
        settings: Box::new(crate::plot::Spec {
            x: "E".into(),
            y: "D".into(),
            group: "A".into(),
            reverse: [true, true],
            ..Default::default()
        }),
        insert: None,
        output: None,
    });
}
fn handle(a: &mut App, q: &Value) -> Result<Vec<Event>> {
    let mut events = vec![];
    if let Some(csv) = q["csv"].as_str() {
        let mut rows = book::Store::new()?;
        for row in csv::ReaderBuilder::new()
            .has_headers(false)
            .from_path(csv)?
            .records()
        {
            rows.push(row?.iter().map(str::to_owned).collect())?
        }
        let name = q["name"].as_str().unwrap_or("Sample");
        a.book = Book::from(Sheet::from(name, rows));
        a.path = Some(format!("{name}.lsheet").into());
        a.book.track()?;
        a.reset();
    }
    if q["workflow"] == true {
        let practice = std::path::Path::new("Vowels.csv");
        a.saving = Choices::new(Some(practice))?;
        recipe(a);
    }
    if let Some(j) = q["select"].as_array() {
        a.select(
            (
                j[0].as_u64().unwrap() as usize,
                j[1].as_u64().unwrap() as usize,
            ),
            false,
        );
        a.reveal = true;
        if j.len() == 4 {
            a.focus = (
                j[2].as_u64().unwrap() as usize,
                j[3].as_u64().unwrap() as usize,
            )
        }
    }
    if let Some(id) = q["method"].as_u64() {
        let m = id as usize;
        match m {
            0 | 1 | 99..=102 => {
                a.open(Panel::Normalize);
                a.stats.norm = Some(match m {
                    0 => 2,
                    1 => 1,
                    99 => 0,
                    _ => m - 97,
                });
                a.stats.mode = usize::from(m == 1);
            }
            80 | 81 => a.open_lab(m - 80),
            82.. => {
                a.open(Panel::Learn);
                a.learning.q.tab = 1;
                a.learning.q.methods = crate::ml::only(m - 82);
                if matches!(m, 95 | 96) {
                    a.learning.q.methods[0] = true;
                    a.learning.q.methods[1] = true
                }
            }
            _ => a.start_stat(m),
        }
        if let Some(config) = q.get("lab") {
            a.lab.q = serde_json::from_value(config.clone())?;
        }
        if (82..=98).contains(&m) {
            let plan = &mut a.learning.q;
            plan.predictors = if m == 98 { "D, E" } else { "C, E" }.into();
            plan.target = match m {
                97 => "",
                98 => "C",
                _ => "D",
            }
            .into();
            if m == 98 {
                plan.event = "F".into();
            }
            plan.trees = 16;
            plan.folds = 3;
        }
        if let Some(v) = q["values"].as_object() {
            let mut spec = serde_json::to_value(&a.stats)?;
            for (k, t) in v {
                spec[k] = t.clone();
            }
            a.stats = serde_json::from_value(spec)?;
        }
    }
    if let Some(data) = q.get("plot") {
        let mut plot: crate::plot::Plot = serde_json::from_value(data.clone())?;
        plot.spec.header = true;
        if q["compute"] == true {
            plot = crate::plot::build(&a.book, &plot.spec, &Progress::default())?;
        }
        a.learning_plot(plot.spec.clone());
        a.graph_done(plot);
    }
    if let Some(j) = q["tab"].as_u64() {
        a.graph.tab = j as usize
    }
    if let Some(s) = q["panel"].as_str() {
        match s {
            "sheets" => {
                a.panel = Panel::None;
                a.dock.show_statistics(false);
            }
            "none" => a.panel = Panel::None,
            "viewer" => {
                a.panel = Panel::None;
                a.dock.show_viewer();
                a.dock.live = false;
            }
            "workflow" => {
                a.panel = Panel::None;
                a.dock.show_workflow();
            }
            "full" => {
                a.panel = Panel::None;
                a.dock.full();
                a.dock.live = false;
            }
            "blocks" => a.open(Panel::Blocks),
            "host" => a.open(Panel::Host),
            "join" => a.open(Panel::Join),
            "appearance" => a.open(Panel::Look),
            "project" => a.open(Panel::Projects),
            "hardware" => a.open(Panel::Hardware),
            "keys" => a.open(Panel::Keys),
            "variables" => a.open(Panel::Variables),
            "save" => a.open(Panel::Save),
            "functions" => a.open(Panel::Functions),
            "header" => a.open_header(1),
            "symbols" => a.open(Panel::Symbols),
            "chart" => a.new_graph(0),
            "find" => a.open(Panel::Find),
            "freeze" => a.open(Panel::Freeze),
            "format" => a.open(Panel::Format),
            "filter" => a.open_filter(false),
            "recode" => a.open_tool(6),
            "dropdown" => a.open(Panel::Dropdown(0)),
            _ => anyhow::bail!("Unknown panel {s}"),
        }
    }
    if let Some(c) = q["count"].as_u64() {
        a.stats.infer.count = c as usize
    }
    if let Some(c) = q["pin"].as_array() {
        a.pins = [
            c[0].as_u64().unwrap() as usize,
            c[1].as_u64().unwrap() as usize,
        ]
    }
    if let Some(c) = q["bg"].as_str() {
        a.style.bg = c.into()
    }
    if let Some(c) = q["fg"].as_str() {
        a.style.fg = c.into()
    }
    if let Some(c) = q["search"].as_str() {
        a.search.text = c.into()
    }
    if let Some(c) = q["rename"].as_str() {
        a.rename = c.into()
    }
    if let Some(c) = q["replacement"].as_str() {
        a.search.replacement = c.into()
    }
    if let Some(c) = q["filter"].as_str() {
        a.filter = c.into()
    }
    if let Some(c) = q["comment"].as_str() {
        a.comment = c.into()
    }
    if let Some(c) = q["split"].as_u64() {
        a.work.split = c as usize
    }
    if let Some(c) = q["input"].as_str() {
        events.push(Event::Text(c.into()))
    }
    if let Some(k) = q["key"].as_str() {
        let key = Key::from_name(k).unwrap();
        for pressed in [true, false] {
            events.push(Event::Key {
                key,
                pressed,
                physical_key: None,
                repeat: false,
                modifiers: Modifiers::NONE,
            });
        }
    }
    if let Some(m) = q["at"].as_array() {
        let pos = pos2(m[0].as_f64().unwrap() as f32, m[1].as_f64().unwrap() as f32);
        events.push(Event::PointerMoved(pos));
        if let Some(pressed) = q["down"].as_bool() {
            events.push(Event::PointerButton {
                pos,
                pressed,
                button: if q["right"] == true {
                    PointerButton::Secondary
                } else {
                    PointerButton::Primary
                },
                modifiers: Modifiers::NONE,
            });
        }
    }
    if let Some(delta) = q["wheel"].as_f64() {
        events.push(Event::MouseWheel {
            unit: MouseWheelUnit::Point,
            delta: vec2(0., delta as f32),
            modifiers: Modifiers::NONE,
        });
    }
    Ok(events)
}
pub fn run() -> Result<()> {
    let mut a = fresh(1)?;
    let mut images = HashMap::<TextureId, ColorImage>::new();
    let mut t = 0.;
    let (mut w, mut h) = (1120, 760);
    for line in std::io::stdin().lock().lines() {
        let q: Value = serde_json::from_str(&line?)?;
        if let Some(theme) = q["new"].as_u64() {
            a = fresh(theme as usize)?;
            images.clear();
            t = 0.;
            w = q["width"].as_u64().unwrap_or(1120) as usize;
            h = q["height"].as_u64().unwrap_or(760) as usize;
        }
        if let Some(width) = q["width"].as_u64() {
            w = width as usize;
        }
        if let Some(height) = q["height"].as_u64() {
            h = height as usize;
        }
        let mut events = handle(&mut a, &q)?;
        let mut n = q["frames"].as_u64().unwrap_or(5).max(1);
        let mut labels = vec![];
        while n > 0 {
            n -= 1;
            t += q["dt"].as_f64().unwrap_or(0.04);
            let output = a.ctx.clone().run(
                RawInput {
                    screen_rect: Some(Rect::from_min_size(Pos2::ZERO, vec2(w as f32, h as f32))),
                    events: std::mem::take(&mut events),
                    time: Some(t),
                    ..Default::default()
                },
                |ctx| a.draw_frame(ctx),
            );
            for (id, update) in &output.textures_delta.set {
                let ImageData::Color(pixels) = &update.image;
                if let Some([x, y]) = update.pos {
                    let dst = images.get_mut(id).unwrap();
                    for (j, row) in pixels.pixels.chunks_exact(pixels.width()).enumerate() {
                        let start = (y + j) * dst.width() + x;
                        dst.pixels[start..start + row.len()].copy_from_slice(row);
                    }
                } else {
                    images.insert(*id, (**pixels).clone());
                }
            }
            if a.job.is_some() && n == 0 {
                while a.job.is_some() {
                    a.poll();
                    std::thread::sleep(Duration::from_millis(2));
                }
                n = 6;
            }
            let free = output.textures_delta.free.clone();
            if n == 0 {
                for s in &output.shapes {
                    if let Shape::Text(text) = &s.shape {
                        let r = text.visual_bounding_rect();
                        let p = r.center();
                        if s.clip_rect.contains(p) {
                            labels.push((
                                text.galley.text().to_owned(),
                                p.x.round() as i32,
                                p.y.round() as i32,
                            ));
                        }
                    }
                }
                if let Some(file) = q["save"].as_str() {
                    let rgb = screens::draw(&a.ctx, output, &images, w, h);
                    std::fs::write(file, rgb)?;
                }
            } else if a.panel == Panel::Chart || a.dock.live {
                std::thread::sleep(Duration::from_millis(12));
            }
            for id in free {
                images.remove(&id);
            }
        }
        println!(
            "{}",
            json!({"labels":labels,"error":a.error,"width":w,"height":h,"rows":a.book.sheet().len()})
        );
    }
    Ok(())
}
