-- DoubleXXP PM & NPC Pack
-- Playermodels + NPCs Aliados (npc_citizen) e Hostis (npc_combine_s)
-- Personagens: juniodevolos, Indy, Vickz, Luis, Rady, Zaigon

local CHARACTERS = {
	{
		id = "juniodevolos",
		name = "juniodevolos",
		pm = "models/player/doublexxp/juniodevolos.mdl",
		ally = "models/npc/doublexxp/female_juniodevolos_ally.mdl",
		hostile = "models/npc/doublexxp/juniodevolos_hostile.mdl",
	},
	{
		id = "indy",
		name = "Indy",
		pm = "models/player/doublexxp/indy.mdl",
		ally = "models/npc/doublexxp/female_indy_ally.mdl",
		hostile = "models/npc/doublexxp/indy_hostile.mdl",
	},
	{
		id = "vickz",
		name = "Vickz",
		pm = "models/player/doublexxp/vickz.mdl",
		ally = "models/npc/doublexxp/male_vickz_ally.mdl",
		hostile = "models/npc/doublexxp/vickz_hostile.mdl",
	},
	{
		id = "luis",
		name = "Luis",
		pm = "models/player/doublexxp/luis.mdl",
		ally = "models/npc/doublexxp/male_luis_ally.mdl",
		hostile = "models/npc/doublexxp/luis_hostile.mdl",
	},
	{
		id = "rady",
		name = "Rady",
		pm = "models/player/doublexxp/rady.mdl",
		ally = "models/npc/doublexxp/female_rady_ally.mdl",
		hostile = "models/npc/doublexxp/rady_hostile.mdl",
	},
	{
		id = "zaigon",
		name = "Zaigon",
		pm = "models/player/doublexxp/zaigon.mdl",
		ally = "models/npc/doublexxp/male_zaigon_ally.mdl",
		hostile = "models/npc/doublexxp/zaigon_hostile.mdl",
	},
}

local NPC_CATEGORY = "DoubleXXP"
list.Set("ContentCategoryIcons", NPC_CATEGORY, "icon16/group.png")

local ALLY_WEAPONS = { "weapon_smg1", "weapon_ar2", "weapon_shotgun", "weapon_pistol" }
local HOSTILE_WEAPONS = { "weapon_smg1", "weapon_ar2", "weapon_shotgun" }
local CITIZEN_UNIQUE = CT_UNIQUE or 4
local ALLY_SPAWNFLAGS = SERVER and bit.bor(SF_NPC_DROP_HEALTHKIT or 8, 65536) or nil

local DOUBLEXXP_NPC_KEYS = {}

for _, char in ipairs(CHARACTERS) do
	-- Playermodel
	player_manager.AddValidModel(char.name, char.pm)
	list.Set("PlayerOptionsModel", char.name, char.pm)

	-- NPC Aliado (Rebelde / Esquadrão do Jogador)
	local allyKey = "npc_doublexxp_" .. char.id .. "_ally"
	DOUBLEXXP_NPC_KEYS[allyKey] = true
	list.Set("NPC", allyKey, {
		Name = char.name .. " (Aliado)",
		Class = "npc_citizen",
		Category = NPC_CATEGORY,
		Model = char.ally,
		Health = 100,
		Weapons = ALLY_WEAPONS,
		SpawnFlags = ALLY_SPAWNFLAGS,
		KeyValues = {
			citizentype = CITIZEN_UNIQUE,
			SquadName = "resistance",
		},
	})

	-- NPC Hostil (IA Tática Combine)
	local hostileKey = "npc_doublexxp_" .. char.id .. "_hostile"
	DOUBLEXXP_NPC_KEYS[hostileKey] = true
	list.Set("NPC", hostileKey, {
		Name = char.name .. " (Hostil)",
		Class = "npc_combine_s",
		Category = NPC_CATEGORY,
		Model = char.hostile,
		Health = 100,
		Weapons = HOSTILE_WEAPONS,
		KeyValues = {
			SquadName = "overwatch",
			Numgrenades = 3,
		},
	})
end

if SERVER then
	hook.Add("PlayerSpawnedNPC", "DoubleXXP_ConfigureSpawnedNPC", function(_, npc)
		if not IsValid(npc) then return end
		if not DOUBLEXXP_NPC_KEYS[npc.NPCName] then return end

		if npc.SetCurrentWeaponProficiency then
			npc:SetCurrentWeaponProficiency(WEAPON_PROFICIENCY_GOOD)
		end
	end)
end
