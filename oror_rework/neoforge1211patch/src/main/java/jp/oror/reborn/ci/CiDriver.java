package jp.oror.reborn.ci;

import java.util.ArrayList;
import java.util.List;
import jp.oror.reborn.citadel.CitadelEvents;
import jp.oror.reborn.vehicle.PilotTest;
import jp.oror.reborn.war.HundredWar;
import net.minecraft.server.MinecraftServer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Dedicated-server checks for CI, started by the JVM property oror.ci (a comma list of citadel, war, pilots): once the
 * server has started, the checks run one after another (each when the one before has logged its result, so their
 * tick times are their own), and when every check has logged its result (or after twenty minutes of ticks) the server
 * stops. Without the property this does nothing.
 */
@EventBusSubscriber(modid = "oror_supreme_bosses")
public final class CiDriver {
    private static final Logger LOG = LoggerFactory.getLogger("OROR CI");
    private static final List<String> CHECKS = new ArrayList<>();
    private static long startedAt = -1;
    private static int next;
    /** Checks that did not begin, or gave no result in LONGEST ticks: the ones after them are run all the same. */
    private static final java.util.Set<String> GIVEN_UP = new java.util.HashSet<>();
    private static final long LONGEST = 64000;
    private static long beganAt;

    private CiDriver() {
    }

    private static long idleUntil = Long.MAX_VALUE;

    @SubscribeEvent
    public static void started(ServerStartedEvent e) {
        String p = System.getProperty("oror.ci", "");
        CHECKS.clear();
        for (String c : p.split(",")) {
            if (!c.isBlank()) {
                CHECKS.add(c.trim());
            }
        }
        startedAt = CHECKS.isEmpty() ? -1 : e.getServer().getTickCount();
        next = 0;
        beganAt = 0;
        GIVEN_UP.clear();
        if (startedAt >= 0) {
            LOG.info("CI checks: {}", CHECKS);
        }
    }

    @SubscribeEvent
    public static void tick(ServerTickEvent.Post e) {
        if (startedAt < 0) {
            return;
        }
        MinecraftServer server = e.getServer();
        long t = server.getTickCount() - startedAt;
        if (next < CHECKS.size() && t >= 100 && (next == 0 || finished(CHECKS.get(next - 1)))) {
            String command = switch (CHECKS.get(next)) {
                case "citadel" -> "oror citadel selftest";
                case "upgrade" -> "oror citadel upgrade";
                case "citadelupdate" -> "oror citadel update test";
                case "war" -> "oror war start 100 test";
                case "pilots" -> "oror pilots test";
                case "landings" -> "oror pilots landings";
                case "arms" -> "oror arms test";
                case "guards" -> "oror guards test";
                case "dodge" -> "oror dodge test";
                case "stamina" -> "oror stamina test";
                case "worn" -> "oror worn test";
                case "spells" -> "oror spells test";
                case "mobs" -> "oror mobs test";
                case "behave" -> "oror behave test";
                case "gunmobs" -> "oror gunmobs test";
                case "story" -> "oror story test";
                case "waza" -> "oror waza test";
                case "royalwaza" -> "oror royalwaza test";
                case "relics" -> "oror relics test";
                case "capitalload" -> "oror capitalload test";
                case "sweep" -> "oror sweep";
                case "gametests" -> "oror gametests";
                case "aa" -> "oror aa test";
                case "villageflight" -> "oror villageflight test";
                case "roads" -> "oror roads test";
                case "villagearms" -> "oror villagearms test";
                case "fuel" -> "oror fuel test";
                case "swords" -> "oror swords test";
                case "crew" -> "oror crew test";
                case "gunposts" -> "oror gunposts test";
                case "raid" -> "oror raid test";
                case "duel" -> "oror duel test";
                case "compass" -> "oror compass test";
                case "huts" -> "oror huts test";
                case "shield" -> "oror shield test";
                case "structures" -> "oror structures audit";
                case "siege" -> "oror siege test";
                case "gods" -> "oror structures gods";
                case "efprobe" -> "oror efprobe test";
                case "forts" -> "oror forts test";
                case "events" -> "oror events test";
                case "godbattle" -> "oror godbattle test";
                case "godraid" -> "oror godraid test";
                case "realms" -> "oror realms test";
                case "sites" -> "oror sites test";
                case "sitesa" -> "oror sites test folk folk_wa folk_heian folk_kara";
                case "sitesb" -> "oror sites test folk_sand folk_terra folk_snow folk_jungle";
                case "sitesc" -> "oror sites test dark dark_ash dark_ice";
                case "keeps" -> "oror sites keeps";
                case "miners" -> "oror miners test";
                case "workshop" -> "oror workshop test";
                case "skyship" -> "oror shiptest";
                case "dockyard" -> "oror dockyard test";
                case "plunder" -> "oror plundertest";
                case "metro" -> "oror metrotest";
                case "metroarts" -> "oror metroartstest";
                case "metrotaboo" -> "oror metrotabootest";
                case "metroworks" -> "oror metroworkstest";
                case "works" -> "oror workstest";
                case "castledrake" -> "oror sites drakes folk folk_wa folk_kara folk_sand folk_snow";
                case "castlewara" -> "oror sites war folk folk_wa folk_kara folk_sand";
                case "castlewarb" -> "oror sites war folk_terra folk_snow folk_jungle folk_heian";
                case "castlewarc" -> "oror sites war dark dark_ash dark_ice";
                case "people" -> "oror people test";
                case "domains" -> "oror domain test";
                case "wildraid" -> "oror wildtest";
                case "purge" -> "oror purgetest";
                case "judgment" -> "oror judgmenttest";
                case "calamity" -> "oror calamitytest";
                case "calamitycapital" -> "oror calamitytest capital";
                case "assault" -> "oror assaulttest";
                case "growth" -> "oror growthtest";
                default -> null;
            };
            if (CHECKS.get(next).equals("idle")) {
                // (r91) six minutes of nothing: whether the capital's chunks stop loading only because the server has
                // run a while (after the story test they never finished)
                idleUntil = server.getTickCount() + 7200;
                LOG.info("CI idling until tick {}", idleUntil);
            }
            if (command != null) {
                LOG.info("CI running /{}", command);
                // (r113) one that throws as it begins never logs a result: the run waited two hours for it (51024146704)
                boolean[] ran = {false};
                server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withCallback((ok, n) -> ran[0] |= ok), command);
                if (!ran[0]) {
                    GIVEN_UP.add(CHECKS.get(next));
                    LOG.error("CI-FAILED {\"check\":\"{}\",\"why\":\"did not begin\"}", CHECKS.get(next));
                }
            }
            beganAt = t;
            next++;
            return;
        }
        if (next > 0 && t - beganAt > LONGEST && !finished(CHECKS.get(next - 1))) {
            GIVEN_UP.add(CHECKS.get(next - 1));
            LOG.error("CI-FAILED {\"check\":\"{}\",\"why\":\"no result in {} ticks\"}", CHECKS.get(next - 1), LONGEST);
        }
        boolean done = next >= CHECKS.size() && CHECKS.stream().allMatch(CiDriver::finished);
        // (r63) 130000 (the siege and the 41 gods' citadels added); (059g) 100000 (was 90000): the checks added in 059g (gun posts, roads, village arms) take some 4,500 ticks more
        if (done || t > 130000) {
            LOG.info("SAFE-UNLOAD {}", jp.oror.reborn.safety.EntityUnloads.report());
            LOG.info("SANE-MOVE {}", jp.oror.reborn.safety.SaneMoves.report());
            LOG.info("CI-DONE {\"complete\":{},\"ticks\":{}}", done, t);
            startedAt = -1;
            server.halt(false);
        }
    }

    private static boolean finished(String check) {
        if (GIVEN_UP.contains(check)) {
            return true;
        }
        return switch (check) {
            case "idle" -> (net.neoforged.neoforge.server.ServerLifecycleHooks.getCurrentServer() == null ? Long.MAX_VALUE : net.neoforged.neoforge.server.ServerLifecycleHooks.getCurrentServer().getTickCount()) >= idleUntil;
            case "citadel" -> CitadelEvents.selftestDone;
            case "upgrade" -> jp.oror.reborn.citadel.CitadelUpgrade.done;
            case "citadelupdate" -> jp.oror.reborn.citadel.CitadelUpdate.testDone;
            case "war" -> HundredWar.resultLogged;
            case "pilots" -> PilotTest.resultLogged;
            case "landings" -> jp.oror.reborn.vehicle.LandingTest.resultLogged;
            case "arms" -> jp.oror.reborn.royal.KingslayerArms.Remake.testLogged;
            case "guards" -> GuardTest.resultLogged;
            case "dodge" -> DodgeTest.resultLogged;
            case "stamina" -> StaminaTest.resultLogged;
            case "worn" -> WornTest.resultLogged;
            case "spells" -> SpellSweep.resultLogged;
            case "mobs" -> MobTraceTest.resultLogged;
            case "behave" -> BehaveTest.resultLogged;
            case "gunmobs" -> GunMobTest.resultLogged;
            case "story" -> jp.oror.reborn.king.KingStoryTest.resultLogged;
            case "waza" -> jp.oror.reborn.waza.WazaTest.resultLogged;
            case "royalwaza" -> jp.oror.reborn.waza.RoyalWazaTest.resultLogged;
            case "relics" -> jp.oror.reborn.relic.RelicTest.resultLogged;
            case "capitalload" -> jp.oror.reborn.citadel.CapitalLoadTest.resultLogged;
            case "sweep" -> OrorSweep.resultLogged;
            case "gametests" -> OrorGameTests.resultLogged;
            case "aa" -> jp.oror.reborn.vehicle.AntiAirTest.resultLogged;
            case "villageflight" -> jp.oror.reborn.VillageFlightTest.resultLogged;
            case "roads" -> jp.oror.reborn.VillageRoadTest.resultLogged;
            case "villagearms" -> jp.oror.reborn.VillageArmsTest.resultLogged;
            case "fuel" -> jp.oror.reborn.FuelTest.resultLogged;
            case "swords" -> jp.oror.reborn.safety.OwnerlessSwords.testLogged;
            case "crew" -> jp.oror.reborn.vehicle.CrewTest.resultLogged;
            case "gunposts" -> jp.oror.reborn.vehicle.GunPostTest.resultLogged;
            case "raid" -> jp.oror.reborn.raid.RaidTest.resultLogged;
            case "duel" -> jp.oror.reborn.duel.DuelTest.resultLogged;
            case "compass" -> jp.oror.reborn.citadel.CapitalCompass.testLogged;
            case "huts" -> jp.oror.reborn.ci.HutTest.resultLogged;
            case "shield" -> jp.oror.reborn.village.BuildingGuard.shieldLogged;
            case "structures" -> StructureAudit.resultLogged;
            case "siege" -> SiegeTest.resultLogged;
            case "gods" -> GodCitadelTest.resultLogged;
            case "efprobe" -> jp.oror.efprobe.EfProbeCore.done;
            case "forts" -> FortTest.resultLogged;
            case "events" -> jp.oror.reborn.EventsTest.resultLogged;
            case "godbattle" -> GodBattleTest.resultLogged;
            case "godraid" -> GodRaidTest.resultLogged;
            case "realms" -> jp.oror.reborn.realm.RealmTest.resultLogged;
            case "miners" -> jp.oror.reborn.realm.MinerTest.resultLogged;
            case "workshop" -> jp.oror.reborn.realm.WorkshopTest.resultLogged;
            case "skyship" -> jp.oror.reborn.sky.SkyShipTest.resultLogged;
            case "dockyard" -> jp.oror.reborn.realm.SkyDockTest.resultLogged;
            case "plunder" -> jp.oror.reborn.realm.SkyRaidTest.resultLogged;
            case "metro" -> jp.oror.reborn.metro.MetroTest.resultLogged;
            case "metroarts" -> jp.oror.reborn.metro.MetroArtsTest.resultLogged;
            case "metrotaboo" -> jp.oror.reborn.metro.MetroTabooTest.resultLogged;
            case "metroworks" -> jp.oror.reborn.metro.MetroWorksTest.resultLogged;
            case "works" -> jp.oror.reborn.realm.WorksTest.resultLogged;
            case "sites", "sitesa", "sitesb", "sitesc", "keeps", "castledrake", "castlewara", "castlewarb", "castlewarc" -> jp.oror.reborn.realm.SiteTest.resultLogged;
            case "people" -> jp.oror.reborn.people.PeopleTest.resultLogged;
            case "domains" -> jp.oror.reborn.movie.DomainTest.resultLogged;
            case "wildraid" -> WildRaidTest.resultLogged;
            case "purge" -> jp.oror.reborn.purge.PurgeTest.resultLogged;
            case "calamity", "calamitycapital" -> CalamityTest.resultLogged;
            case "assault" -> jp.oror.reborn.raid.AssaultTest.resultLogged;
            case "judgment" -> jp.oror.reborn.taboo.JudgmentTest.resultLogged;
            case "growth" -> jp.oror.reborn.realm.GrowthTest.resultLogged;
            default -> true;
        };
    }
}
