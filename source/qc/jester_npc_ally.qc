$modelname "npc/doublexxp/female_juniodevolos_ally.mdl"

$bodygroup "body"
{
	studio "jester_ref.smd"
}

$bodygroup "outline"
{
	studio "jester_outline.smd"
	blank
}

$surfaceprop "flesh"
$contents "solid"
$illumposition 0 0 34
$mostlyopaque

$cdmaterials "models/player/doublexxp/"

$attachment "eyes" "ValveBiped.Bip01_Head1" 2.5 -4.0 0.0 rotate 0 -80 -90
$attachment "mouth" "ValveBiped.Bip01_Head1" 0.8 -5.0 0.0 rotate 0 -80 -90
$attachment "chest" "ValveBiped.Bip01_Spine2" 5.0 4.0 0.0 rotate 0 90 90
$attachment "forward" "ValveBiped.forward" 0 0 0 rotate 0 0 0
$attachment "anim_attachment_RH" "ValveBiped.Anim_Attachment_RH" 0 0 0 rotate 0 0 0
$attachment "anim_attachment_LH" "ValveBiped.Anim_Attachment_LH" 0 0 0 rotate 0 0 0
$attachment "anim_attachment_head" "ValveBiped.Bip01_Head1" 0 0 0 rotate -90 -90 0

$cbox 0 0 0 0 0 0
$bbox -18 -18 0 18 18 72

$sequence "reference" {
	"jester_idle.smd"
	fps 1
}

$includemodel "humans/female_shared.mdl"
$includemodel "humans/female_ss.mdl"
$includemodel "humans/female_gestures.mdl"
$includemodel "humans/female_postures.mdl"

// Hat & skirt jiggle physics
$jigglebone "jester_hat_L"
{
	is_flexible
	{
		length 10
		tip_mass 0
		pitch_stiffness 120
		pitch_damping 6
		yaw_stiffness 120
		yaw_damping 6
		along_stiffness 100
		along_damping 5
		angle_constraint 35
	}
}

$jigglebone "jester_hat_R"
{
	is_flexible
	{
		length 10
		tip_mass 0
		pitch_stiffness 120
		pitch_damping 6
		yaw_stiffness 120
		yaw_damping 6
		along_stiffness 100
		along_damping 5
		angle_constraint 35
	}
}

$jigglebone "jester_skirt_L"
{
	is_flexible
	{
		length 8
		tip_mass 0
		pitch_stiffness 160
		pitch_damping 8
		yaw_stiffness 160
		yaw_damping 8
		along_stiffness 120
		along_damping 6
		angle_constraint 25
	}
}

$jigglebone "jester_skirt_R"
{
	is_flexible
	{
		length 8
		tip_mass 0
		pitch_stiffness 160
		pitch_damping 8
		yaw_stiffness 160
		yaw_damping 8
		along_stiffness 120
		along_damping 6
		angle_constraint 25
	}
}

$collisionjoints "jester_phys.smd"
{
	$mass 65
	$inertia 10
	$damping 0.01
	$rotdamping 1.5
	$rootbone "ValveBiped.Bip01_Pelvis"

	$jointconstrain "ValveBiped.Bip01_Spine2" x limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_Spine2" y limit -30 30 0
	$jointconstrain "ValveBiped.Bip01_Spine2" z limit -30 30 0

	$jointconstrain "ValveBiped.Bip01_Head1" x limit -45 45 0
	$jointconstrain "ValveBiped.Bip01_Head1" y limit -35 35 0
	$jointconstrain "ValveBiped.Bip01_Head1" z limit -45 45 0

	$jointconstrain "ValveBiped.Bip01_L_UpperArm" x limit -90 90 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" y limit -90 90 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" z limit -90 90 0

	$jointconstrain "ValveBiped.Bip01_L_Forearm" x limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" y limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" z limit -120 10 0

	$jointconstrain "ValveBiped.Bip01_R_UpperArm" x limit -90 90 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" y limit -90 90 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" z limit -90 90 0

	$jointconstrain "ValveBiped.Bip01_R_Forearm" x limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" y limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" z limit -120 10 0

	$jointconstrain "ValveBiped.Bip01_L_Thigh" x limit -45 45 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" y limit -45 45 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" z limit -90 45 0

	$jointconstrain "ValveBiped.Bip01_L_Calf" x limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" y limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" z limit -10 120 0

	$jointconstrain "ValveBiped.Bip01_R_Thigh" x limit -45 45 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" y limit -45 45 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" z limit -90 45 0

	$jointconstrain "ValveBiped.Bip01_R_Calf" x limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" y limit -10 10 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" z limit -10 120 0
}
