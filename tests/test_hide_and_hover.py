"""Ctrl+H hides the selection; the pre-highlight under the cursor."""
import colorsys
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QApplication
from hertzon.gui import viewer


def _rgb(hexcolor):
    h = hexcolor.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def test_ctrl_h_hides_the_selected_body():
    QApplication.instance() or QApplication([])
    import hertzon.gui.main_window as MW
    w = MW.MainWindow()
    bound = [a for a in w.actions() if a.shortcut() == QKeySequence("Ctrl+H")]
    assert len(bound) == 1 and bound[0].text() == "Hide Selection", [a.text() for a in bound]
    w.des.add_object("CreateBox", name="body", Position="0,0,0", XSize="10mm", YSize="10mm", ZSize="10mm")
    w.des.add_object("CreateBox", name="other", Position="20mm,0,0", XSize="5mm", YSize="5mm", ZSize="5mm")
    w.doc.select([MW.Pick("body")])
    assert w.des.obj("body").visible and w.des.obj("other").visible
    bound[0].trigger()                                   # what Ctrl+H does
    assert not w.des.obj("body").visible and w.des.obj("other").visible
    assert w.doc.selection == []                         # a hidden body is deselected, not left highlighted
    # Show Selection / Show All still bring it back
    w.show_all()
    assert w.des.obj("body").visible


def test_the_pre_highlight_is_classic_by_default_and_subtle_with_the_option(monkeypatch):
    from hertzon.gui import view_options
    from hertzon.gui.viewer import HOVER, _hover_look
    monkeypatch.setattr(view_options, "enabled", lambda key, default=None: False)
    assert _hover_look("#ffb000") == ("#ffb000", 0.45, 0.6, 4, 12)               # what Hertzon always drew
    monkeypatch.setattr(view_options, "enabled", lambda key, default=None: key == "view/subtle_hover")
    assert _hover_look("#ffb000")[0] == HOVER


def test_the_subtle_hover_highlight_is_pale_and_not_the_selection_colour():
    hov_h, hov_s, hov_v = colorsys.rgb_to_hsv(*_rgb(viewer.HOVER))
    sel_h, sel_s, _ = colorsys.rgb_to_hsv(*_rgb(viewer.HIGHLIGHT))
    assert hov_s <= 0.35 < sel_s                         # pale, against the saturated gold of the selection
    assert min(abs(hov_h - sel_h), 1 - abs(hov_h - sel_h)) > 0.25      # another hue: hover and selection never look alike
    assert viewer.HOVER_OBJECT_OPACITY <= 0.2 and viewer.HOVER_FACE_OPACITY <= 0.3   # was 0.45 / 0.6 in saturated orange
    assert viewer.HOVER_LINE_WIDTH <= 3 and viewer.HOVER_POINT_SIZE <= 10             # was 4 / 12
