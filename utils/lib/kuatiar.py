#!/usr/bin/env python3
# @file: kuatiar.py
# @brief: Kuatiar is the interface abstractor for Ekaaty Applications
#
# SPDX-FileCopyrightText: 2026 Christian Tosta
# SPDX-License-Identifier: GPL-3.0-only
##

import sys
import shutil

try:
    from rich.box import Box
    from rich.console import Console
    from rich.json import JSON
    from rich.padding import Padding
    #from rich.panel import Panel
    from rich.table import Table
    from rich.theme import Theme
    from rich.tree import Tree
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


class Symbol:
    """
    @brief Isolated structural symbols and glyphs.
    """
    # Expanders
    EXPANDER_COLLAPSED:         str = "+"
    EXPANDED_EXPANDED:          str = "-"

    # Item bullets (levels 0 to 6)
    ITEM_BULLET_LEVEL_0:        str = "▪"
    ITEM_BULLET_LEVEL_1:        str = "▫"
    ITEM_BULLET_LEVEL_2:        str = "•"
    ITEM_BULLET_LEVEL_3:        str = "◦"
    ITEM_BULLET_LEVEL_4:        str = "‣"
    ITEM_BULLET_LEVEL_5:        str = "▹"
    ITEM_BULLET_LEVEL_6:        str = "⬥"
    ITEM_BULLET_LEVEL_7:        str = "⬦"

    # Line chars
    LINE_CHAR_UNDER_STRONG:     str = "▬"
    LINE_CHAR_UNDER_THIN:       str = "▁"
    LINE_CHAR_SOLID_STRONG:     str = "━"
    LINE_CHAR_SOLID_THIN:       str = "─"
    LINE_CHAR_DASHED_STRONG:    str = "╍"
    LINE_CHAR_DASHED_THIN:      str = "╌"
    LINE_CHAR_DOTTED_STRONG:    str = "┉"
    LINE_CHAR_DOTTED_THIN:      str = "┄"

    # Status Symbols
    STATUS_GENERIC:             str = "▪"
    STATUS_HINT:                str = "⟡"
    STATUS_SUCCESS:             str = "✔"
    STATUS_ERROR:               str = "✗"
    STATUS_CRITICAL:            str = "▲"
    STATUS_WARNING:             str = "✱"
    STATUS_DEBUG:               str = "❖"

    # Title Indicators (level 0 to 5)
    TITLE_LEVEL_0:              str = "❱❱❱"
    TITLE_LEVEL_1:              str = "❱❱"
    TITLE_LEVEL_2:              str = "❱"
    TITLE_LEVEL_3:              str = "›››"
    TITLE_LEVEL_4:              str = "››"
    TITLE_LEVEL_5:              str = "›"

    # Highlighted items
    HIGHLIGHT_STRONG:           str = "▬"
    HIGHLIGHT_THIN:             str = "▁"

    # Miscellaneous
    MISC_FLAG:                  str = "⚑"
    MISC_ARROW_RIGHT:           str = "🢂"
    MISC_TERMINAL:              str = "$"
    TERMINAL:                   str = "$"
    MISC_NONE:                  str = ""


class ThemePalette:
    """
    @brief Centralized semantic color palette for Ekaaty Applications.
    Mirrors the structural levels of the Symbol system for exact UX alignment
    and overrides classic terminal colors with soft, high-contrast hex aesthetics.
    """

    # Base/Global Colors (Vinyl-Dark Konsole)
    COLOR_DEFAULT:          str = "#fcfcfc"       # Chalk White / Foreground
    COLOR_HIGHLIGHT:        str = "#62aeef"       # Dodger Blue
    COLOR_MUTED:            str = "#abb2bf"       # Slate Gray

    # Title System Hierarchy (Mapped under Color4 Blue and Color6 Cyan variations)
    TITLE_LEVEL_0:          str = "bold #62aeef"  # Bold Dodger Blue / Macro level
    TITLE_LEVEL_1:          str = "#55b6c2"       # Dark Cyan / Sub-routine level
    TITLE_LEVEL_2:          str = "#5293c8"       # Intense / Steel Blue / Local action level
    TITLE_LEVEL_3:          str = "dim #62aeef"   # Dimmed Dodger Blue / Micro context level
    TITLE_LEVEL_4:          str = "dim #55b6c2"   # Dimmed Dark Cyan / Conceptual sub-block level
    TITLE_LEVEL_5:          str = "dim #abb2bf"   # Dimmed Slate Gray / Deep metadata level

    # Item Bullets & Logs Hierarchy
    ITEM_LEVEL_0:           str = "#62aeef"       # Dodger Blue / Root bullet level
    ITEM_LEVEL_1:           str = "dim #62aeef"   # Dimmed Dodger Blue
    ITEM_LEVEL_2:           str = "#abb2bf"       # Slate Gray / Default for local streaming logs
    ITEM_LEVEL_3:           str = "dim #abb2bf"   # Dimmed Slate Gray
    ITEM_LEVEL_4:           str = "#55b6c2"       # Dark Cyan / Secondary list marker
    ITEM_LEVEL_5:           str = "dim #55b6c2"   # Dimmed Dark Cyan
    ITEM_LEVEL_6:           str = "#272b32"       # Charcoal Gray / Background alternate
    ITEM_LEVEL_7:           str = "dim #272b32"   # Dimmed Charcoal Gray

    # Status Message Semantics (Vinyl-Dark Classic ANSI Colors)
    STATUS_INFO:            str = "#62aeef"       # Dodger Blue
    STATUS_SUCCESS:         str = "#98c379"       # Sage Green
    STATUS_WARNING:         str = "#e4c079"       # Mellow Yellow
    STATUS_ERROR:           str = "#d2646d"       # Coral Red
    STATUS_CRITICAL:        str = "bold #d2646d"  # Bold Coral Red / Fatal execution errors
    STATUS_DEBUG:           str = "#c778dd"       # Orchid Purple

    # Classic/Standard Color Mappings (Nominal translation overrides for Rich Theme)
    COLOR_GOLD:             str = "bold #e4c079"  # Vibrant Gold / Amber
    COLOR_YELLOW:           str = "#e4c079"       # Mellow Yellow
    COLOR_RED:              str = "#d2646d"       # Coral Red
    COLOR_BLUE:             str = "#5293c8"       # Steel Blue
    COLOR_GREEN:            str = "#98c379"       # Sage Green
    COLOR_CYAN:             str = "#55b6c2"       # Dark Cyan
    COLOR_PURPLE:           str = "#c778dd"       # Orchid Purple
    COLOR_WHITE:            str = "#ffffff"       # Pure White
    COLOR_GRAY:             str = "#abb2bf"       # Slate Gray

    # Borders
    COLOR_BORDER:           str = "dim #ffffff"   # Dimmed Pure White / Structural horizontal line styles

    # Style Modifiers
    STYLE_DIM:              str = "dim"           # Faint/low intensity text modifier
    STYLE_BOLD:             str = "bold"          # High intensity text modifier

    # DevOps & Filesystem Specialized Assets
    COLOR_LINK:             str = "#c778dd"       # Orchid Purple / Symlinks and pointer cross-references
    COLOR_FOLDER:           str = "#62aeef"       # Dodger Blue / Directories and submodule paths
    COLOR_FILE:             str = "#fcfcfc"       # Chalk White / Configuration files and pure source code
    COLOR_OBJECT:           str = "#e4c079"       # Mellow Yellow / External entities, addons, modules, and plugins


    @staticmethod
    def create_rich_theme() -> Theme:
        """Generates a native Rich Theme object mapped directly to the semantic palette."""
        return Theme({
            # Base Semantic Palette
            "default":          ThemePalette.COLOR_DEFAULT,
            "highlight":        ThemePalette.COLOR_HIGHLIGHT,
            "muted":            ThemePalette.COLOR_MUTED,

            # Headers Hierarchy
            "title_0":          ThemePalette.TITLE_LEVEL_0,
            "title_1":          ThemePalette.TITLE_LEVEL_1,
            "title_2":          ThemePalette.TITLE_LEVEL_2,
            "title_3":          ThemePalette.TITLE_LEVEL_3,
            "title_4":          ThemePalette.TITLE_LEVEL_4,
            "title_5":          ThemePalette.TITLE_LEVEL_5,

            # Functional Status States
            "info":             ThemePalette.STATUS_INFO,
            "success":          ThemePalette.STATUS_SUCCESS,
            "warning":          ThemePalette.STATUS_WARNING,
            "error":            ThemePalette.STATUS_ERROR,
            "critical":         ThemePalette.STATUS_CRITICAL,
            "debug":            ThemePalette.STATUS_DEBUG,

            # Absolute Classic Color Overrides (Tag Backward Compatibility)
            "gold":             ThemePalette.COLOR_GOLD,
            "yellow":           ThemePalette.COLOR_YELLOW,
            "red":              ThemePalette.COLOR_RED,
            "blue":             ThemePalette.COLOR_BLUE,
            "green":            ThemePalette.COLOR_GREEN,
            "cyan":             ThemePalette.COLOR_CYAN,
            "purple":           ThemePalette.COLOR_PURPLE,
            "white":            ThemePalette.COLOR_WHITE,
            "gray":             ThemePalette.COLOR_GRAY,

            # Structural Style Modifiers
            "dim":              ThemePalette.STYLE_DIM,
            "bold":             ThemePalette.STYLE_BOLD,
            "border":           ThemePalette.COLOR_BORDER,

            # DevOps Specialized Environment Tokens
            "link":             ThemePalette.COLOR_LINK,
            "folder":           ThemePalette.COLOR_FOLDER,
            "file":             ThemePalette.COLOR_FILE,
            "object":           ThemePalette.COLOR_OBJECT,
        })



class ConsoleReporter:
    """
    @brief Semantic CLI rendering engine using Rich Console Markup
            and dynamic indentation, consolidating messaging via status.
    """
    def __init__(self) -> None:
        if RICH_AVAILABLE:
            self.theme = ThemePalette.create_rich_theme()
            self.console = Console(theme=self.theme, markup=True)
            self.err_console = Console(theme=self.theme, markup=True, stderr=True)
        else:
            self.console = None
            self.err_console = None


    @staticmethod
    def tab(level: int = 1) -> str:
        """Generates dynamic indentation spacing based on the given level."""

        return "  " * level


    @staticmethod
    def message(msg: str, level: int = 0, color: str = None) -> str:
        """Formats a message with dynamic indentation and optional markup."""
        indent = ConsoleReporter.tab(level)

        if color and str(color).lower() != 'none':
            return f"{indent}[{color.lower().strip()}]{msg}[/{color.lower().strip()}]"

        return f"{indent}{msg}"


    def line(self, level: int = 0, color: str = "default", type: str = None, style: str = None) -> None:
        """Draws a horizontal separator line synchronized with window size using Symbol types and styles."""

        if level < 0: return

        # Levels 0: under | 1: solid | Level 2: dashed | Level 3+: dotted
        t = (type or {0: "under", 1: "solid", 2: "dashed"}.get(level, "dotted")).lower().strip()

        # Level 0/1: strong | Level 2+: thin
        s = (style or {0: "strong", 1: "strong"}.get(level, "thin")).lower().strip()

        # Resolve color from level
        color = (color or getattr(ThemePalette, f'TITLE_LEVEL_{level}', "default"))

        # Resolve used char, the max size, and print the line
        (self.console.print if self.console else print)(
            self.message(f" " +
                {
                    ("under", "strong"):  Symbol.LINE_CHAR_UNDER_STRONG,
                    ("under", "thin"):    Symbol.LINE_CHAR_UNDER_THIN,
                    ("dashed", "strong"): Symbol.LINE_CHAR_DASHED_STRONG,
                    ("dashed", "thin"):   Symbol.LINE_CHAR_DASHED_THIN,
                    ("dotted", "strong"): Symbol.LINE_CHAR_DOTTED_STRONG,
                    ("dotted", "thin"):   Symbol.LINE_CHAR_DOTTED_THIN,
                    ("solid", "strong"):  Symbol.LINE_CHAR_SOLID_STRONG,
                }.get((t, s), Symbol.LINE_CHAR_SOLID_THIN) * max(
                    shutil.get_terminal_size(fallback=(80, 24)).columns - (level * 2 + 4), 10
                ),
                level=level,
                color=color
            )
        )


    def title(self, text: str, level: int = 0, up_line: str = None,
              sub_line: str = None, color: str = None) -> None:
        """Renders an uppercase header with optional top/bottom lines and color."""

        title = getattr(Symbol, f'TITLE_LEVEL_{level}', Symbol.TITLE_LEVEL_5)

        if up_line is not None:
            self.line(style=f"{up_line}", level=level, color=color)

        (self.console.print if self.console else print)(
            f"\n " + self.message(
                f"[bold]{title}[/bold] {text.upper()}",
                level=1 if level < 0 else level,
                color=color or {0: "title_0", 1: "title_1"}.get(level, "default")
            )
        )

        if 0 <= level < 2 and bool(sub_line) is not False:
            self.line(style=f"{sub_line}", level=level, color=color)
        else:
            self.line(style=None, level=level, color=color)


    def item(self, msg: str, nested: bool = False, level: int = 0, symbol: str = None) -> None:
        """Renders progression items with layout spacing for nested levels using structural bullets."""

        lvl = level + 1 if nested else level

        (self.console.print if self.console else print)(
            self.message(
                f"[bold]{symbol or getattr(Symbol, f'ITEM_BULLET_LEVEL_{lvl}', Symbol.ITEM_BULLET_LEVEL_7)}[/bold] {msg}",
                level=lvl,
                color="gray"
            )
        )


    def status(self, level_type: str, msg: str, ilevel: int = 1) -> None:
        """Maps string keys into status states using semantic theme markers without text prefixes."""
        lvl = level_type.lower().strip()

        config_map = {
            "completed": (Symbol.STATUS_SUCCESS, "success", False),
            "done":      (Symbol.STATUS_SUCCESS, "success", False),
            "success":   (Symbol.STATUS_SUCCESS, "success", False),
            "succ":      (Symbol.STATUS_SUCCESS, "success", False),
            "warning":   (Symbol.STATUS_WARNING, "warning", False),
            "warn":      (Symbol.STATUS_WARNING, "warning", False),
            "error":     (Symbol.STATUS_ERROR,   "error",   True),
            "critical":  (Symbol.STATUS_CRITICAL, "critical",True),
            "crit":      (Symbol.STATUS_CRITICAL, "critical",True),
            "debug":     (Symbol.STATUS_DEBUG,   "debug",   False),
            "dbg":       (Symbol.STATUS_DEBUG,   "debug",   False),
            "notice":    (Symbol.STATUS_GENERIC, "cyan",    False),
            "noti":      (Symbol.STATUS_GENERIC, "cyan",    False),
            "info":      (Symbol.STATUS_GENERIC, "info",    False),
            "none":      (Symbol.MISC_NONE,      "info",    False),
        }

        sym, color, is_err = config_map.get(lvl, (Symbol.STATUS_GENERIC, "gray", False))
        formatted = self.message(f"[bold]{sym}[/bold] {msg}", level=ilevel, color=color)

        if self.console:
            (self.err_console.print if is_err else self.console.print)(formatted)
        else:
            print(formatted, file=sys.stderr if is_err else sys.stdout)


    def table(self, data: dict, style: dict = None) -> None:
        """Renders an industrial summary table with strict header line positioning and input style validation."""

        """
        TODO: Table level
        Usage Example:

        reporter = self.ui

        # somente dados
        payload = {
            "title": "\rSubmodules Repository Context Overview", # '\r' resets indentation
            "headers": ["DevOps Component Target", "Current Context Status"],
            "Active Branch": "main",
            "Repository State": "healthy",
            "Total Submodules": "5 loaded",
            "Last Commit Hash": "0a1b2c3d4e5f",
            "Workspace Path": "/home/tosta/Workspaces/SIG/sigerp3"
        }

        # somente formatação
        style = {
            "title": {
                "level": 2,
                "color": "title_1" # opcional
            },
            "header": {
                "color": "blue",
                "background": None,
                "line": "thin" # linha abaixo do texto das colunas do header
            },
            "box": {
                "border": ("strong", "none", "strong", "none"), # top, right, bottom, left (corrigir para mesma ordem do Padding)
                "background": None,
                "color": "dim white"
            }
        }

        reporter.table(data=payload, style=style)
        """

        # Normalize configuration layers from style dictionary
        s_cfg = style or {}
        t_style = s_cfg.get("title", {})
        h_style = s_cfg.get("header", {})
        b_style = s_cfg.get("box", {})

        # Render embedded title context if defined in data payload
        if data and "title" in data:
            self.title(
                text=str(data["title"]),
                level=-t_style.get("level", 1),
                color=t_style.get("color", "title_1")
            )

        # Graphical rendering flow using Rich engine
                # 3. Graphical rendering flow using Rich engine
        if self.console:
            from rich.errors import StyleSyntaxError

            # If the color string is invalid or unknown to Rich, it triggers StyleSyntaxError
            b_color = b_style.get("color", "border")
            try:
                self.console.get_style(b_color)
            except (StyleSyntaxError, Exception):
                b_color = "border"

            h_color = h_style.get("color", "title_1")
            try:
                self.console.get_style(h_color)
            except (StyleSyntaxError, Exception):
                h_color = "title_1"

            # Validate structural line types against Symbol system definitions
            valid_lines = ["strong", "thin", "dashed", "dotted"]

            box_tuple = b_style.get("border", ("strong", "none", "strong", "none"))
            top_line = str(box_tuple).lower().strip() if box_tuple and len(box_tuple) > 0 else "strong"
            if top_line not in valid_lines: top_line = "strong"

            h_line = str(h_style.get("line", "thin")).lower().strip()
            if h_line not in valid_lines: h_line = "thin"

            # Validate background styles dynamically
            h_bg = h_style.get("background")
            if h_bg:
                try:
                    self.console.get_style(f"on {h_bg}")
                except (StyleSyntaxError, Exception):
                    h_bg = None

            b_bg = b_style.get("background")
            if b_bg:
                try:
                    self.console.get_style(f"on {b_bg}")
                except (StyleSyntaxError, Exception):
                    b_bg = None

            # Build strict inline Rich styles
            h_style_str = f"{h_color} bold" + (f" on {h_bg}" if h_bg else "")
            b_style_str = f"{b_style.get('color', 'default')}" + (f" on {b_bg}" if b_bg else "")

            # Render top structural layout edge line
            if box_tuple and box_tuple != "none" and top_line != "none":
                self.line(level=1, color=b_color, type="solid", style=top_line)

            # Instantiate base grid with explicit ratio mapping
            t_obj = Table(
                show_header="headers" in data,
                header_style=h_style_str,
                style=b_style_str,
                width=max(shutil.get_terminal_size(fallback=(80, 24)).columns - (1 * 2 + 4), 10),
                box=None, show_edge=False, show_lines=False, pad_edge=False, padding=(0, 4, 0, 0)
            )

            t_obj.add_column(style=h_style_str, ratio=2, no_wrap=True)
            t_obj.add_column(style="default", ratio=3)

            # Render decoupled column headers layout
            if "headers" in data:
                h_table = Table(show_header=True, header_style=h_style_str, style=b_style_str, width=t_obj.width, box=None, show_edge=False, show_lines=False, pad_edge=False, padding=t_obj.padding)
                h_table.add_column(data["headers"][0], ratio=2, no_wrap=True)
                h_table.add_column(data["headers"][1], ratio=3)

                self.console.print(Padding(h_table, (0, 0, 0, 4)))

                # Render synchronized header divider line exactly below column text
                if h_line != "none":
                    self.line(level=1, color=b_color, type="solid", style=h_line)

            # Populate data fields dynamically inline into body container
            body_table = Table(show_header=False, style=b_style_str, width=t_obj.width, box=None, show_edge=False, show_lines=False, pad_edge=False, padding=t_obj.padding)
            body_table.add_column(ratio=2, no_wrap=True)
            body_table.add_column(ratio=3)

            (lambda t: [t.add_row(str(k), str(v)) for k, v in sorted(data.items()) if k not in ("title", "headers")] and t)(body_table)

            self.console.print(Padding(body_table, (0, 0, 0, 4)))

            # Render bottom structural edge layout line
            if box_tuple and box_tuple != "none":
                bot_line = str(box_tuple[2]).lower().strip() if len(box_tuple) > 2 else "strong"
                if bot_line not in valid_lines: bot_line = "strong"
                self.line(level=1, color=b_color, type="solid", style=bot_line)
            print()

        # Standalone plain-text streaming fallback (Headless environment logs)
        else:
            print()
            if "headers" in data:
                print(self.message(f"{str(data['headers']).upper():<24} {str(data['headers']).upper()}", level=1))
                self.line(level=1, style="thin")

            for key, value in sorted(data.items()):
                if key not in ("title", "headers"):
                    print(self.message(f"{key:<24} {value}", level=1))

            self.line(level=1, style="strong")


    def flux_diagram(self, steps: list, label: str = "Flux Diagram: ") -> None:
        """Renders an industrial horizontal workflow pipeline diagram using the internal status engine."""

        if not steps or not isinstance(steps, list): return

        # Build the horizontal track chaining step badges separated by muted arrow glyphs inline
        arrow_sep = " [bold link]➔[/bold link] "
        track_markup = arrow_sep.join(
            [f"[black on blue]  {str(step).strip()}  [/black on blue]" for step in steps]
        )

        self.status("info", f"{label.strip()}\n", ilevel=1)
        self.status("none", track_markup, ilevel=1)
        self.console.print()


    def json_dump(self, data_dict: dict) -> None:
        """Renders dictionary attributes as beautifully formatted and themed JSON string."""

        if self.console:
            self.console.print(Padding(JSON(json_dumps(data_dict, ensure_ascii=False, indent=4)), (1, 0, 1, 4)))
        else:
            print(f"\n{json_dumps(data_dict, ensure_ascii=False, indent=4)}\n")



