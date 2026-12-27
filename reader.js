const menus = document.querySelectorAll(".menu");

function closeMenus(except) {
    for (const menu of menus) {
        if (menu !== except) {
            menu.open = false;
        }
    }
}

document.addEventListener("click", (event) => {
    closeMenus(event.target.closest(".menu summary")?.parentElement);
});

document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") {
        return;
    }

    const menu = document.querySelector(".menu[open]");
    if (menu) {
        menu.open = false;
        menu.querySelector("summary").focus();
    }
});

function trackSection() {
    const sections = [...document.querySelectorAll(".reader section")];
    const links = [...document.querySelectorAll(".chapters a")];
    let selected;

    function update() {
        const bottom = window.scrollY + innerHeight >= document.body.scrollHeight - 2;
        const passed = sections.filter((section) => section.getBoundingClientRect().top <= 148);
        const active = bottom ? sections.at(-1) : passed.at(-1) || sections[0];
        if (active === selected) {
            return;
        }

        selected = active;
        for (const link of links) {
            if (link.hash === "#" + active.id) {
                link.setAttribute("aria-current", "location");
            } else {
                link.removeAttribute("aria-current");
            }
        }

        const label = active.querySelector("h2")?.textContent || "Overview";
        document.querySelector(".current-title").textContent = label;
        revealLink(document.querySelector(".sidebar a[aria-current]"));
    }

    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
}

function revealLink(link) {
    const sidebar = link.closest(".sidebar");
    const item = link.getBoundingClientRect();
    const bounds = sidebar.getBoundingClientRect();

    // Scroll only the contents rail. Moving the document would interrupt reading.
    if (item.bottom > bounds.bottom || item.top < bounds.top) {
        sidebar.scrollTop += item.top - bounds.top - bounds.height / 2;
    }
}

if (document.querySelector(".reader")) {
    trackSection();
}
