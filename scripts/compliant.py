# SPDX-License-Identifier: CERN-OHL-P-2.0
"""Monolithic rail interface: YZ profile, constant axial thickness X."""
import cadquery as cq


def compliant_profile(p, *, coupon=False, labeled=False, beam=None, engagement=None):
    w=p['rail_width']/2; c=p['fit_clearance']; t=p['flange_thickness_assumed']
    s=p['partition_thickness']/2; d=p['divider_depth']/2
    e=p['snap_engagement'] if engagement is None else engagement
    b=p['snap_beam_thickness'] if beam is None else beam
    r=p['snap_root_radius']; gap=2*r
    under=-t-c; bottom=under-p['toe_thickness']; inner=w+c; outer=inner+b
    root=under+p['snap_flexure_length']; shoulder=root+r+p['snap_root_web']
    z1=c+p['foot_height']; top=z1+p['divider_height']
    if coupon: top=shoulder+2
    fixed_outer=-w-c-p['hook_wall']; tip=w-e
    assert 0<e<w and 0<b and r>0 and c>0 and s>0 and -bottom<p['rail_height']
    assert d>max(outer,-fixed_outer) and 0<gap<inner+w and root>c and top>shoulder>z1
    assert p['toe_thickness']>p['snap_tip_flat']>0 and p['snap_root_web']>0
    # The open slot terminates in a semicircle; the outer arm bends away from rail.
    # The lower ramp moves the arm outward during insertion, while the horizontal
    # upper face of the toe is the retention shoulder.
    wp=cq.Workplane('YZ',origin=(-s,0,0)).moveTo(-d,top)
    if labeled:
        a=p['snap_label_length']/2; h=p['snap_label_height']
        assert 0<a<d and h>0
        wp=wp.lineTo(-a,top).lineTo(-a,top+h).lineTo(a,top+h).lineTo(a,top)
    wp=(wp.lineTo(d,top).lineTo(d,shoulder).lineTo(outer,shoulder)
        .lineTo(outer,bottom).lineTo(inner,bottom)
        .lineTo(tip,under-p['snap_tip_flat']).lineTo(tip,under)
        .lineTo(inner,under).lineTo(inner,root)
        .threePointArc((inner-r,root+r),(inner-gap,root))
        .lineTo(inner-gap,c).lineTo(-w-c,c).lineTo(-w-c,under)
        .lineTo(-w+e,under).lineTo(-w+e,bottom).lineTo(fixed_outer,bottom)
        .lineTo(fixed_outer,z1).lineTo(-d,z1).close())
    return wp.extrude(2*s)


def snap_variants(p):
    """Three isolated test coupons: baseline, thinner beam, reduced engagement."""
    return {
        'DR-003-fit-baseline': compliant_profile(p,coupon=True),
        'DR-003-fit-soft': compliant_profile(p,coupon=True,beam=p['snap_coupon_soft_beam']),
        'DR-003-fit-low-engagement': compliant_profile(p,coupon=True,engagement=p['snap_coupon_low_engagement']),
    }
