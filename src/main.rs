use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};
fn main() -> std::io::Result<()> {
    let mode = env::args().nth(1).expect("build | rollback | status");
    let p = Path::new("lab/B/citizen/scripting/lua/scheduler.lua");
    let orig = fs::read_to_string("lab/A/citizen/scripting/lua/scheduler.lua")?;
    assert_eq!(
        format!("{:x}", Sha256::digest(orig.as_bytes())),
        "a533b4c61a28a144acb3c04bfc5df7ea19193cbc2fed266a0f7ff5afc176805c",
        "unsupported scheduler"
    );
    let old = "local di = debug_getinfo(handlerFn)";
    let label = "('event %s [%s[%d..%d]]'):format(eventName, di.short_src, di.linedefined, di.lastlinedefined)";
    for s in [old, label, "local eventHandlers = {}"] {
        assert_eq!(orig.matches(s).count(), 1);
    }
    // Exactly one cached name per live function. A shared handler can receive
    // several event names, so a function-only cache hit would be incorrect.
    let lookup = format!(
        r"local item = ocLabels[handlerFn]
                    if not item or item.name ~= eventName then
                        local di = debug_getinfo(handlerFn, 'S')
                        item = {{name=eventName, label={label}}}
                        ocLabels[handlerFn] = item
                    end"
    );
    let patched = orig
        .replace(
            "local eventHandlers = {}",
            "local eventHandlers = {}\nlocal ocLabels = setmetatable({}, {__mode='k'})",
        )
        .replace(old, &lookup)
        .replace(&format!("end, {label})"), "end, item.label)");
    assert!(patched.contains("end, item.label)"));
    // Separate experiment: cache labels by registration table so alternating
    // names on the same callback cannot evict each other. Do not edit lab/B.
    if mode == "scoped" {
        let scoped=patched
            .replace("local ocLabels = setmetatable({}, {__mode='k'})", "")
            .replace("local item = ocLabels[handlerFn]", "local labels = eventHandlerEntry.ocLabels\n                    if not labels then\n                        labels = setmetatable({}, {__mode='k'})\n                        eventHandlerEntry.ocLabels = labels\n                    end\n                    local item = labels[handlerFn]")
            .replace("if not item or item.name ~= eventName then","if not item then")
            .replace("ocLabels[handlerFn] = item","labels[handlerFn] = item");
        assert!(!scoped.contains("ocLabels["));
        let dest = Path::new("lab/scoped.lua");
        if dest.exists() {
            assert_eq!(fs::read_to_string(dest)?, scoped);
        } else {
            fs::write(dest, &scoped)?;
        }
        println!("scoped {:x}", Sha256::digest(scoped.as_bytes()));
        return Ok(());
    }
    let current = fs::read_to_string(p)?;
    assert!(
        current == orig || current == patched,
        "unexpected changes in B"
    );
    let backup = Path::new("lab/scheduler.original");
    if !backup.exists() {
        fs::write(backup, &orig)?;
    }
    assert_eq!(fs::read_to_string(backup)?, orig);
    let target = match mode.as_str() {
        "build" => &patched,
        "rollback" => &orig,
        "status" => &current,
        _ => panic!("unknown operation"),
    };
    if *target != current {
        let tmp = p.with_extension("oc.tmp");
        fs::write(&tmp, target)?;
        fs::rename(tmp, p)?;
    }
    assert_eq!(&fs::read_to_string(p)?, target);
    println!(
        "{} {:x}",
        if *target == orig {
            "stock"
        } else {
            "event-labels"
        },
        Sha256::digest(target.as_bytes())
    );
    Ok(())
}
