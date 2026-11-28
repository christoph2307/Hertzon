"""The solver geometry uses the seam turn that relieved the display mesh."""
import gmsh
from hertzon.kernel import occ as K


mm = 1e-3


def _mesh_3d(design, ev, **kw):
    """The geometry the way the solver builds it, all volumes fragmented against each other, then the 3D mesh."""
    K.ensure_gmsh("solver")
    gmsh.model.remove()
    gmsh.model.add("solver")
    ctx = K.build_design(design, ev, **kw)
    vols = [x for dt in ctx.built.values() for x in dt if x[0] == 3]
    gmsh.model.occ.fragment(vols, [], removeObject=True, removeTool=True)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", 4 * mm)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
    gmsh.model.mesh.generate(3)
    return len(gmsh.model.mesh.getElementsByType(4)[0])


def test_solver_geometry_gets_the_seam_turn_that_relieved_the_display_mesh(tmp_path):
    """A seam on the crossing of two round faces of equal radius defeats gmsh's mesher: the display mesh and the
    solver's volume mesh both failed ('Impossible to mesh periodic surface'). The display pass finds a turn that
    works (K.LAST_SEAM_TURN); the solver builds its geometry with it, and the volume mesh then succeeds."""
    from hertzon.model.design import Command, Design, Project
    d = Design(units="mm")
    p = Project(designs=[d])
    stem = d.add_object("CreateCylinder", name="stem", material="copper", CenterPosition="0,0,0",
                           Axis="Z", Radius="9mm", Height="24mm")
    branch = d.add_object("CreateCylinder", name="branch", material="copper", CenterPosition="0,0,19.2mm",
                        Axis="Y", Radius="9mm", Height="-18mm")        # two round faces of equal radius cross
    stem.history.append(Command.new("Unite", Tools="branch", KeepOriginals="False"))
    branch.consumed_by = "stem"
    ev = d.evaluator(p)
    K.ensure_gmsh("probe")
    gmsh.model.remove()
    gmsh.model.add("probe")
    ctx = K.build_design(d, ev)
    K.tessellate(ctx)
    assert K.LAST_SEAM_TURN > 0, "the display mesh needed no relief: the model no longer reproduces the failure"
    assert _mesh_3d(d, ev, seam_turn=K.LAST_SEAM_TURN) > 100
