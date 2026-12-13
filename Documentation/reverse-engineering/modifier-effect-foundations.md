# Properties, modifiers and effects: configuration versus effective state

This overview and selected native audit support reusable mod research. Binary SHA-256 is `b02b7b98761d6138093010b0e01c327c14f904822a4391d2c32a10e27e709535`; addresses are RVAs. [The receipt](baseline/evidence/modifier-effect-foundations-20261213.json) pins current extracted inputs, independent instruction anchors and six actual Rizin/Ghidra exports. Names are analyst descriptions, not recovered native API declarations. No game code, hook or script command was executed.

## Broad system map and value of deeper work

A useful chain is authored property -> inherited/default configuration -> applicable source/target -> effective value or cached contribution -> consumer -> invalidation/rebuild. These stages are separate. A schema field or read-only item tooltip does not establish how multiple live effects combine.

| Family | Current evidence and representative fields | Reusable mod value | Depth chosen / next proof |
| --- | --- | --- | --- |
| Factory upgrades | Current complete schema includes ProductivityUpgrade/BaseProductivity, AdditionalOutput, ReplaceInputs, InputAmountUpgrade and planting/area fields. | Production extensions and diagnosing item configuration. | Deep selected AdditionalOutput binding/getter below; actual factory-cycle execution and stacking remain open. |
| Warehouse capacity | [Existing native lifecycle audit](economy-storage-lifecycle.md) joins WarehouseUpgrade.StorageCapacityModifier to provider sum, difference from previous contribution, area capacity delta and final current clamp. | Capacity fixes, effects and rebuild behavior. | Reuse that closed bounded chain; no second reconstruction was justified. Notification/invalidation scheduling still needs its own audit. |
| Population and residences | Current PopulationUpgrade names ResidentsUpgrade/ResidentMax, StressUpgrade/StressFactor and InputBenefitModifier. ResidenceUpgrade includes separate need/consumption vectors and heat, research, workforce and tax fields. | Needs, occupancy and income changes. | Schema overview; full consumption/income runtime equations remain unproved, as recorded in [the discrepancy register](../reference/discrepancies.md#q004-population-consumption-and-income-units). High benefit, higher cost than the selected query. |
| Building services and maintenance | BuildingUpgrade binds distinct Upgrade names for MaintenanceAmountFactor, satisfaction distance, incident resolver and workforce. | Broad building behavior and effect debugging. | Schema overview; do not assume one percentage equation for all fields. |
| Combat and movement | Complete current AttackerUpgrade, AttackableUpgrade and VehicleUpgrade definitions were read. They own distinct attack, hitpoint/heal and movement fields. | Ship/unit balance and later combat fixes. | Schema overview; recipient-specific arithmetic/refresh not audited here. |
| Buff/effect targeting | ItemEffect.EffectTargets references ItemEffectTargetPool/UpgradeList; ItemEffect also declares AllowStacking. Buff itself supplies display/fluff metadata. BuffFactory and ConditionIsBuffed are separate properties. | Applying/restricting effects and observing availability. | Definitions identify layers; flattening, stacking and removal need actual runtime consumers before an extension. No native AreaBuff property was established by this pass. |

The [portable schema index](baseline/property-families.json) contains 40 property definitions whose names end in Upgrade or contain Buff. That is schema discovery coverage, not 40 audited effect implementations. The selected complete schemas and sample template/assets were read. Further native effort should follow a concrete effective-value consumer or a reusable application/removal operation, rather than assuming all similarly named fields share arithmetic.

## Current Vanilla input audit

The complete relevant definitions were read from current properties-toolone.xml, including nested AdditionalOutput entries. Current defaults and the complete FestivalBuff template were inspected. Full assets 142430 (HarvestFestivalProductionBuff) and 142923 (SpiritualFestivalAfricaProdBuff) have no BaseAssetGUID. FestivalBuff includes FactoryUpgrade, BuildingUpgrade, ItemEffect and Buff among other properties; a template is not inheritance from another concrete asset.

Asset 142430 explicitly configures ProductivityUpgrade Value=50/Percental=1 and MaintenanceUpgrade Value=-100/Percental=1. Its AdditionalOutput entries have product GUIDs 1010257, 120016, 1010259 and 1010258, cycles 8/9/10/11 and Amount=1. These are configuration facts, not an observed final productivity, maintenance charge or output rate. The native schema describes a cycle as every Nth production cycle; no real-time unit or speed-normalized output rate is derived here.

The AdditionalOutput schema is a vector of Product, ForceProductSameAsFactoryOutput, AdditionalOutputCycle and Amount. Its cycle/amount authoring minima are 1. InputAmountUpgrade is a different product/amount vector; its summation/nonnegative wording is schema documentation, not independently proved native arithmetic in this pass. OutputAmountFactorUpgrade is explicitly deprecated in favor of AdditionalOutput. Main assets/templates/defaults/schema/datasets full-file hashes are pinned. Archive/native build correspondence remains unestablished beyond their independently recorded identities.

## Native binding and selected read-only access

Factory configuration binder `0x220C060` takes config RCX and source reader RDX. Its named AdditionalOutput branch uses the vector at config +0x20/+0x28 and handles explicitly present/reset and per-entry reads. Individual element binder `0x220BB30` establishes the layout:

| AdditionalOutput element offset | Native binding | Representation |
| --- | --- | --- |
| +0x00 | Product | DWORD asset GUID |
| +0x04 | ForceProductSameAsFactoryOutput | Boolean byte; binder supplies zero fallback |
| +0x08 | AdditionalOutputCycle | int32 |
| +0x0C | Amount | int32 |

The vector stride is 0x10. The common binding path also names ProductivityUpgrade at config +0x10 and OutputAmountFactorUpgrade at +0x18. Their custom Upgrade representation and final arithmetic are deliberately not reconstructed from these offsets alone.

Selected CItemAsset accessor `0x202A0E0` resolves internal property discriminator 0x338. Its nullable configuration result is checked by the selected dispatcher branch before reading the matching AdditionalOutput vector. Missing property does not create an upgrade.

## Lua wrapper, expression path and index semantics

The current scoped Lua capture records `registry.CItemAssetTextSource*MT.GetAdditionalOutputAmount`. Registration at 0x1704BB8 points to wrapper `0x17081B0`. That wrapper requires exactly one explicit integer-tagged argument (tag 0x13), takes its low DWORD and calls generated query builder `0x170E3B0`. It pushes one integer result after signed extension from EAX. This establishes that wrapper's width and arity, not every parallel Python/TextSource argument conversion.

The old textsourcelist.json calls the argument index. The current native bounds independently prove zero-based indexing. The receiver's selected asset GUID comes from its own +8 field; the explicit argument is not that GUID.

`0x170E3B0` builds the AdditionalOutputAmount expression and argument into global request/path records of stride 0x38, then calls common path compiler `0x7339B0`, followed by expression/result helpers. That global vector is not proved to be an asynchronous gameplay-job queue. The [object foundations](object-component-foundations.md) explain the shared builder and facade distinction. Its final numeric text conversion uses base 10, tests that some characters were consumed and errno remains zero; it defaults its local integer to zero. A zero result is not by itself proof that a configured output amount was zero.

In CItemAsset dispatcher `0x170AA10`, the selected alias CRC32 is 0x9B8C2380. The case requires one expression argument, evaluates/converts it to integer, resolves the receiver's asset, then resolves the property. A converted signed index below zero returns fallback zero. Otherwise it compares against `(vectorEnd-vectorBegin)/16 - 1`; an index above that bound also returns zero. The valid case reads element +0x0C and formats that int32 result into the expression result. Missing asset/property also produces the local zero. Argument conversion failure takes the common unhandled/fallback route; it is not evidence of a stable public exception contract.

The same dispatcher has independently identified AdditionalOutputProduct and AdditionalOutputCycle alias tests at CRCs 0xA6358A62 and 0x47F85ACE. Their selected paths use the same zero-based bounds and offsets +0x00/+0x08 respectively. The full dispatcher contains many other members; only the named cases and their relevant shared/failure paths were audited.

A CItemAsset getter reads configured item/buff data. It does not report the effective productivity of a live factory, prove that the effect targets that factory or count produced goods. A mutable selected-asset receiver must be re-established for the operation; no safe cross-callback proxy-retention contract is inferred. The registry name identifies a captured scope, not a fully certified public root construction expression.

## Integration guidance and stopping boundary

For broad mod access, configuration queries are relatively low-cost to expose because the existing Lua/native expression route already supplies them. The useful next independent primitive is an actual effect apply/remove or effective-value/rebuild operation with recipient identity and invalidation semantics, not an extra alias around these getters. Python interpreter availability does not automatically add that primitive; compare [script runtime bridges](script-runtime-bridges.md) and [event foundations](event-update-foundations.md).

Before using a live-effect operation, establish target selection, source identity, duplicate/stack policy, cached prior contribution, invalidation triggers, removal/teardown, serialization and authoritative command context. The already audited warehouse chain is one concrete example of additive contribution and later clamping; its formula is not a universal Upgrade contract.

Remaining native frontiers are production-cycle output consumption, arbitrary modifier arithmetic/stacking, target-pool flattening and effect application/removal, inherited config cloning beyond the sampled no-base assets, recipient refresh scheduling, full receiver lifetime, numerical extremes, save/load and multiplayer acceptance. Current effort deliberately favors one complete parameter/configuration-reader chain and a broad annotated family map. No game installation, native invocation, patch, save write or publication occurred.
