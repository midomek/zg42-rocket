# ZG-42 livery = horizontal colour bands only, because they can be PRINTED with filament colour changes (M600) at given
# layer heights - no paint. Bands are in assembly z (mm from the aft end); print heights are relative to each part's base.
import bpy

COL = {'black': (0.02, 0.02, 0.025), 'white': (0.86, 0.87, 0.89), 'orange': (0.95, 0.30, 0.02), 'grey': (0.25, 0.25, 0.28)}
# part -> (base z in assembly, base colour, [(z0, z1, colour), ...])
LIVERY = {
    'FinCan': (0.0, 'black', []),
    'Coupler': (90.0, 'black', []),
    'UpperBody': (123.0, 'white', [(230.0, 246.0, 'black'), (250.0, 254.0, 'orange')]),
    'NoseCone': (253.0, 'orange', [(283.0, 287.0, 'white'), (392.0, 410.0, 'black')]),
}

def colour_changes():
    """Per part: list of (print height mm, new filament colour) for the slicer's colour-change markers."""
    out = {}
    for part, (base, c0, bands) in LIVERY.items():
        ch = []
        for z0, z1, c in bands:
            ch.append((round(z0 - base, 1), c)); ch.append((round(z1 - base, 1), c0))
        out[part] = [x for x in ch if x[0] > 0]
    return out

def band_material(part):
    base, c0, bands = LIVERY[part]
    m = bpy.data.materials.new('Livery_' + part); m.use_nodes = True; nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); bsdf.inputs['Roughness'].default_value = 0.45
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    color = nt.nodes.new('ShaderNodeRGB'); color.outputs[0].default_value = (*COL[c0], 1); last = color.outputs[0]
    for z0, z1, c in bands:
        g0 = nt.nodes.new('ShaderNodeMath'); g0.operation = 'GREATER_THAN'; g0.inputs[1].default_value = z0; nt.links.new(sep.outputs['Z'], g0.inputs[0])
        l1 = nt.nodes.new('ShaderNodeMath'); l1.operation = 'LESS_THAN'; l1.inputs[1].default_value = z1; nt.links.new(sep.outputs['Z'], l1.inputs[0])
        both = nt.nodes.new('ShaderNodeMath'); both.operation = 'MULTIPLY'; nt.links.new(g0.outputs[0], both.inputs[0]); nt.links.new(l1.outputs[0], both.inputs[1])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; nt.links.new(both.outputs[0], mix.inputs['Factor'])
        nt.links.new(last, mix.inputs[6]); mix.inputs[7].default_value = (*COL[c], 1); last = mix.outputs[2]
    nt.links.new(last, bsdf.inputs['Base Color'])
    return m
