from test_service_work import designers, its_fix, screen_bug  # noqa
def test_dbg(world, git):
    world, chat, flow = screen_bug(world, git)
    world.store.flow_skip(flow, "investigate", "skip")
    world.store.flow_design(flow, True, "first")
    world.works.fixes.look()
    print("designer", [one["state"] for one in designers(world, chat)], world.store.state()["design_sets"])
    world.store.flow_design(flow, False, "back", [])
    world.works.fixes.look()
    print("after", [(t["title"], t["state"], t["agreed"].get("designs")) for t in world.store.tasks()], world.store.flow_of(chat)["steps"][1]["write_up"])
    world.works.wake()
    world.goes_on()
    work = its_fix(world, chat)
    print(world.store.flow_of(chat)["at"], work.task["state"])
