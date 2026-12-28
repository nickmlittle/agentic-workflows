# The terminal ae's tests, sorted

For taking the terminal ae out without losing a rule that matters. The question for each test: **would this still matter if there were no terminal?**

| Kind | What happens to it |
| --- | --- |
| **Lasting** | Stays as it is |
| **Mixed** | The rule matters, the test doesn't. It goes once the test that's named beside it, on the new ae, has the rule |
| **Old** | Only protects something that goes. It goes with that |

Names are without `test_`, and files without `tests/` and `.py`. A test in bold is new, made for this list.

This is the first part: **VS Code, tidy up's lead dev, and workers in terminals**. What the lead in a terminal, cmux and the panel need comes in the second part, and stays until those go. That's marked "later" here.

## In short

- Nothing marked `old` in these files has to last as it is. But some rules that the new ae keeps were tested nowhere else. Those have new tests, in bold below. The one about hooks in git's settings is in the set.
- Three rules aren't kept by the new ae at all, or only in part. They're under "Not kept by the new ae".
- `test_briefing` has no mark `old`, though all of it is about what's typed to an agent in a terminal.

## VS Code

Goes first, by itself: `test_vscode`, `standin_vscode.js`, `scripts/try_vscode.py`, and the job on GitHub.

### Mixed

| The rule that lasts | Tested by, until now | On the new ae |
| --- | --- | --- |
| ae only listens on this laptop, and only to who has the key of this start. Nobody else on the laptop can read that key | `only_someone_with_the_key_is_heard`, `only_the_owner_can_read_the_key`, `it_listens_on_the_laptop_only`, `the_key_goes_when_the_window_does` | `gate/test_service_web`: `no_request_works_without_the_key`, `nobody_else_on_the_laptop_can_read_it`, `it_listens_on_this_laptop_only`, `each_start_has_its_own_key` |
| What an agent starts counts as that agent, never as the owner or as another agent | `an_agent_opened_by_another_gets_its_own_name`, `a_window_is_opened_when_the_project_has_none` | `session_contract`: `is_started_in_its_folder_as_an_agent_and_not_as_a_child_of_ours` |
| A message that ae gave up on never arrives later without ae knowing. If ae can't be sure, it says so and never sends it again by itself | `a_stuck_window_gives_up_in_time_and_types_nothing_later`, `a_stuck_terminal_gives_up_in_time_and_types_nothing_later`, `enter_is_not_typed_once_ae_has_given_up`, `a_message_that_was_not_entered_is_told_apart` | `gate/test_sessions`: `what_it_took_too_long_to_take_may_have_arrived`, `what_is_sent_while_it_tidies_up_did_not_go_in`. `test_session_programs`: `a_line_of_which_only_a_part_was_read_did_not_go_in` |
| Nothing that's written can become part of a command on Windows | `what_an_npm_script_starts_is_started_directly`, `an_npm_script_for_javascript_is_started_with_node`, `any_other_script_is_refused` | `session_contract`: `refuses_what_a_command_could_take_for_something_else`, `gets_its_instructions_whole`. Messages aren't in a command any more |
| A long message arrives whole | `the_longest_message_is_typed_in_time` | **`test_service_kept_words`: `a_long_message_arrives_whole`**. `gate/test_service_store`: `messages_keep_their_order_and_every_character` |
| An AI tool that isn't there, or doesn't start, is said, and nothing half-started stays | `a_tool_that_is_not_there_opens_nothing`, `a_tool_that_does_not_start_leaves_no_tab` | `test_service_engine`: `a_tool_that_is_not_there_is_said_and_never_swapped`. `session_contract`: `says_when_it_is_not_installed` |
| No agent works in a folder that the owner hasn't said yes to | `a_folder_not_yet_trusted_is_explained` | `gate/test_service_leads`: `a_folder_needs_a_yes_first`. `session_contract`: `refuses_a_folder_nobody_said_yes_to` |
| Stopping an agent waits until it has really ended, with all that it started, and touches nothing else | `closing_waits_for_the_agent_to_end_and_leaves_the_rest`, `closing_an_agent_that_does_not_end_says_so` | `session_contract`: `stopping_ends_all_it_started`. `test_session_programs`: `ends_one_that_will_not_end_by_itself`. `gate/test_not_in_each_others_way`: `what_the_owner_does_to_one_touches_no_other` |
| Another program that got the same number is never taken for the agent | `another_program_with_the_same_number_is_not_the_agent` | `test_session_programs`: `leaves_a_group_that_someone_else_has_by_now`. `gate/test_leftovers`: `only_what_a_killed_ae_started_is_ended` |
| An agent that ended by itself is noticed, and never counts as still at work | `an_agent_that_ended_is_seen_as_closed`, `agents_of_a_window_that_was_closed_are_closed`, `an_agent_that_has_ended_is_closed_whatever_its_window_says` | `session_contract`: `says_so_when_it_ends_by_itself_and_leaves_nothing_behind`. `test_service_engine`: `an_agent_that_ae_lost_track_of_is_not_waited_for` |
| An agent that never gets going doesn't wait without a word | `the_sidebar_shows_a_slow_start_as_needing_the_owner`, `the_sidebar_shows_a_first_message_that_never_goes_in` | `test_service_workers`: `takes_too_long`, `one_that_never_reports_comes_back_as_unreadable` |

### Later

| Test | Why |
| --- | --- |
| `when_a_process_began_is_the_same_in_every_time_zone` | It's about `process.began`, which cmux uses too, and nothing else tests it. **Move it to a file of its own when VS Code goes,** and take it out with cmux |

### Old

About windows, tabs, columns, the cursor, the sidebar and the extension itself:

- The tests of `TerminalContract` as `TestVSCode` runs them. cmux still runs them.
- Opening: `an_agent_opens_in_its_projects_window`, `a_new_agent_leaves_the_cursor_and_is_never_started_again_by_vs_code`, `the_first_agent_does_not_seem_to_be_in_use`, `opening_gives_up_before_the_core_does`, `agents_share_a_column`, `without_the_extension_it_says_to_run_setup`, `two_windows_with_the_same_session_are_told_apart`, `a_window_is_found_by_a_folder_added_to_it`, `a_window_that_crashed_does_not_get_in_the_way`.
- Typing: `enter_waits_until_the_message_has_been_taken_in`, `nothing_is_typed_while_the_owner_is_using_that_agent`, `a_message_that_waited_for_the_owner_is_typed_when_they_leave`, `an_agent_is_not_in_use_while_the_owner_is_in_a_file`, `an_agent_moved_to_the_panel_is_in_use_whatever_file_is_open`.
- Finding it again: `an_agent_is_still_known_after_the_extension_restarts`, `an_agent_is_not_taken_for_ended_where_ps_cannot_run`, `going_to_an_agent_brings_its_window_up`.
- The sidebar: `the_sidebar_shows_what_ae_list_shows`, `the_sidebar_does_not_take_an_older_run_for_this_one`, `going_to_the_next_agent_that_needs_the_owner`.
- The extension: `an_extension_from_another_version_says_what_to_do`, `setting_up_adds_the_extension_once`, `a_changed_extension_is_offered_again`, `a_company_that_blocks_the_extension_is_reported`, `vs_code_is_found_with_its_version`, `vs_code_is_found_when_code_is_not_on_the_path`.

### Elsewhere

These stay, but name VS Code and have to change with it: `gate/test_settings`: `settings_come_back_as_saved`. `gate/test_workflows`: `getting_ready_only_fetches_things`, `everything_leaves_out_no_test`. `test_panel`: `everything_is_loaded_before_an_upgrade_can_replace_it`. `test_screen`: `the_longest_lines_fit_in_80_columns_on_windows`.

## Tidy up's lead dev

Goes with workers in terminals: `test_lead_dev`, and the tests of it in `test_tidy_phone`, `test_claude` and `test_agent_limit`. Tidy up itself stays until the panel goes. The new ae has no such agent: it clears up after its own work, and asks the owner about whatever is left.

`test_tidy_phone` takes `shop`, `imports`, `dev` and more from `test_lead_dev`, so those move first.

ae's fixes for a worktree (`worktrees.put_right` and what it uses) have no other user than the lead dev, so they go too. Two tests in the set call them directly, in `gate/test_nothing_is_lost`:

- `an_env_file_is_kept_in_the_main_folder_only_where_there_is_none_and_git_ignores_it` goes with them. The new ae never copies an `.env` file.
- `what_may_hold_secrets_is_never_committed_with_the_rest` has a lasting rule that the new ae doesn't keep. **It stays, with `worktrees.holds_secrets`, until that's decided:** see below.

### Mixed

| The rule that lasts | Tested by, until now | On the new ae |
| --- | --- | --- |
| **ae runs no hook in a worktree where an agent has been, also not one from git's settings.** One that it can't switch off stops it | `a_commit_runs_no_hook_from_gits_settings_either`, `a_hook_that_cannot_be_switched_off_stops_the_commit`, `a_hook_without_a_name_does_not_run_either`, `a_hook_whose_name_ae_cannot_read_stops_the_commit` | **`gate/test_hooks_in_gits_settings`: `ae_switches_off_every_one_as_it_merges_and_clears_up`, `and_as_it_makes_a_copy_or_shows_what_changed`, `one_without_a_name_is_switched_off_too`, `with_one_that_cannot_be_switched_off_ae_runs_nothing_there`** |
| Nor one from a folder | `a_commit_runs_none_of_the_repos_hooks`, `adding_files_runs_no_hook_either` | `gate/test_nothing_planted_runs`: `no_hook_or_program_that_an_agent_left_for_git_runs_in_aes_hands` |
| An agent's answer is only text and one of a few known things. What ae can't read counts for nothing | `its_answer_is_only_text_and_one_of_the_known_fixes`, `an_answer_may_have_brackets_in_its_text` | `gate/test_rules_worker`: `one_that_cannot_be_read_says_what_is_wrong`, `a_whole_report_is_read`. `gate/test_service_web`: `what_an_agent_wrote_is_never_a_page` |
| An answer only counts for the question it was given to | `an_answer_to_another_question_does_not_count` | `gate/test_service_store`: `an_answer_is_only_for_the_decision_it_names`. `test_service_workers`: `a_report_from_before_a_message_does_not_count` |
| One that only reads can't change anything, and a tool that can't hold it to that isn't started | `it_is_opened_to_read_only_and_not_as_one_of_the_developers`, `a_tool_that_cannot_be_held_to_that_is_not_opened`. `test_claude`: `one_that_only_reads_has_nothing_to_change_or_run_anything_with`, `nothing_else_it_is_started_with_gives_it_more` | `gate/test_worker_limits`: `a_reviewer_changes_nothing`, `without_a_sandbox_a_reviewer_only_looks_and_never_asks`. `gate/test_sessions`: `one_that_only_reads_has_no_tool_for_files_in_a_sandbox_either`, `one_that_cannot_be_held_to_its_limits_is_not_started` |
| No agent gets a secret to read | `no_value_from_an_env_file_reaches_it_or_the_screen_or_any_file_of_ae`, `a_file_in_a_folder_for_secrets_is_one_too`, `other_usual_names_of_secret_files_are_known`, `more_usual_names_of_secret_files_are_known`, `ordinary_files_are_not_taken_for_secrets`. `test_claude`: `it_may_open_the_projects_but_no_file_that_holds_secrets` | Sign-ins and `.env` files: `gate/test_worker_limits`: `neither_reads_sign_ins_keys_or_what_ae_keeps`, `reads_no_env_file_by_any_of_its_usual_names`. `gate/test_service_copies`: `what_git_ignores_is_there_but_no_secret_and_git_overlooks_it`. **The rest isn't kept: see below** |
| A file that may hold secrets doesn't get into a commit unnoticed | `ae_does_not_suggest_a_commit_that_it_should_not_make`, `a_change_in_an_env_file_that_git_follows_is_not_committed` | **Not kept: see below** |
| Nothing is deleted that changed since the owner looked, or was written in the last moment | `a_file_saved_during_a_fix_is_never_deleted_unasked`, `files_let_go_stay_until_the_folder_goes_and_only_those`, `what_it_said_no_longer_counts_once_the_worktree_has_changed`, `asked_again_it_looks_again_first`, `one_let_go_stays_if_the_main_folders_own_changes_before_it_is_deleted` | `gate/test_nothing_is_lost`: `files_left_after_the_merge_go_only_if_the_owner_says_so_and_only_those_they_saw`. `test_service_engine`: `what_is_written_there_in_the_last_moment_is_kept`, `deleting_takes_exactly_the_files_that_were_named` |
| Work isn't called merged when ae can't tell | `without_github_it_does_not_say_that_one_can_go`, `one_that_ae_cannot_tell_is_merged_is_never_ticked`, `without_github_a_fix_does_not_make_it_can_go`, `without_github_one_that_is_fixed_by_itself_says_so_too` | `gate/test_nothing_is_lost`: `work_that_is_not_merged_or_that_nobody_can_say_it_of_stays`. `gate/test_merging_guards`: `a_worktree_stays_until_its_work_is_merged` |
| Nothing is done under the hands of an agent that's at work | `one_with_an_agent_at_work_can_only_wait`, `an_agent_that_began_meanwhile_stops_the_fix` | `gate/test_rules_workflow`: `it_is_not_changed_or_dropped_under_an_agents_hands_or_a_merge`. `gate/test_service_work`: `work_is_not_dropped_while_an_agent_is_at_it` |
| Whatever stops an agent is said, and what was done until then stays | `if_it_stops_early_what_it_said_stays_and_the_page_says_so`, `whatever_stops_it_is_said` | `test_service_workers`: `what_went_wrong_comes_back_as_what_it_is`. `gate/test_nothing_is_lost`: `whatever_stops_an_agent_its_files_stay` |
| What was made for an agent to read doesn't stay behind | `what_was_left_to_read_by_a_panel_that_was_closed_is_gone` | `test_service_engine`: `a_copy_from_before_ae_was_killed_is_removed_as_it_starts` |
| Without a name and email for git, ae asks before it changes anything | `without_a_name_git_asks_for_one_before_anything_is_changed` | **`test_service_told_before`: `without_a_name_for_git_nothing_is_made`** |

### Old

The lead dev's questions and fixes, its rows and keys on the page, and its window. Each fix is a way to get rid of worktrees that ae never made:

- As signed off: `example_3_env_local_only_in_the_worktree_is_copied_with_f_and_then_d_deletes_it`, `example_4_if_that_copy_fails_nothing_is_deleted_and_it_says_so`, `example_6_a_on_one_worktree_gives_advice_on_that_one_only_and_ticks_nothing`, `example_7_a_on_a_second_one_while_the_first_is_being_read_puts_it_next_in_line`.
- Asking: `it_reads_them_all_and_ticks_only_those_that_can_go_as_they_are`, `all_fixes_at_once_first_say_what_will_happen_to_each`, `the_owner_can_leave_while_it_reads`, `a_moves_one_to_the_front_while_it_reads_them_all`, `stop_closes_its_window_and_the_next_question_opens_another`, `one_lead_dev_answers_every_question`, `one_left_by_another_panel_is_closed_first`, `from_the_page_that_d_shows_it_can_be_asked_about_that_one`, `letting_go_is_no_second_way_to_delete_it_and_lose_them`, `f_says_why_there_is_nothing_to_fix`, `when_its_window_needs_the_owner_the_page_says_so_and_goes_there`, `it_is_no_project_and_done_it_does_not_need_the_owner`.
- Keeping an `.env` file: `a_copy_is_never_over_anything_even_if_it_came_just_now`, `nothing_is_copied_where_git_would_not_ignore_it`, `one_beside_gets_another_name_if_that_is_taken`, `finishing_stays_as_strict_with_one_kept_beside`, `a_copy_is_as_private_as_the_file_was`, `half_a_copy_does_not_stay`, `two_with_the_same_env_file_can_both_go_after_one_fix`, `two_with_env_files_that_differ_can_both_be_kept`, `advice_on_an_env_file_is_dropped_if_the_main_folders_own_has_gone`, `advice_on_an_env_file_is_dropped_if_either_has_changed`, `a_change_behind_a_link_counts_too`, `a_file_in_an_env_folder_is_copied_with_f_like_any_other`, `a_copy_to_a_folder_that_is_not_there_is_not_suggested`, `no_fix_for_an_env_file_that_cannot_be_compared`, `another_file_with_the_same_size_and_time_counts_as_a_change`, `a_copy_of_a_link_to_a_folder_is_not_suggested`, `a_folder_with_very_many_env_files_is_listed_once_and_cut_short`.
- Committing for the owner: `a_merged_one_with_a_new_file_is_not_merged_any_more_once_that_is_committed`, `a_commit_that_fails_leaves_what_was_staged_as_it_was`, `a_commit_that_was_made_all_the_same_is_not_half_undone`, `a_fix_for_two_things_does_both`, `from_the_page_that_d_shows_files_can_be_committed_first`, `a_branch_that_two_worktrees_have_is_not_committed_to`, `a_second_worktree_of_the_branch_made_since_stops_the_commit`.
- The page: `nothing_is_wider_or_higher_than_the_window`, `one_that_was_deleted_by_hand_is_not_said_to_be_there`, `one_that_was_deleted_by_hand_does_not_stop_the_other_fixes`, `what_was_done_is_said_too_if_it_changed_meanwhile`.
- In `test_tidy_phone`: `the_lead_dev_reads_them_and_its_fix_is_a_choice`, `one_can_be_read_by_itself`, `a_merged_one_whose_file_may_go_is_not_said_to_lose_nothing`, `what_it_said_is_forgotten_when_it_is_asked_again`, `it_can_be_stopped`.
- In `test_claude`: `it_has_the_owners_model_all_the_same`.
- In `test_agent_limit`: `the_lead_dev_of_tidy_up_takes_no_place`.

### Later

Two in `test_lead_dev` are about tidy up and not about the lead dev, and go with the panel: `a_list_that_just_fits_does_not_scroll`, `a_branch_in_two_folders_is_not_promised_to_go`.

## Workers in terminals

`ae open`, `ae task`, `ae review`, opening one again, and the panel's "Quick task" and "Start an agent on a ticket": `test_agent_limit`, `test_open_again`, most of `test_terminal_commands` and `test_tasks`, and the roles in `test_briefing`.

### Mixed: how many at once

`test_agent_limit`. On the new ae the owner's number counts pieces of work, over all projects.

| The rule that lasts | Tested by, until now | On the new ae |
| --- | --- | --- |
| Never more at once than the owner allows, also if several begin at the same moment | `one_too_many_is_refused_and_leaves_nothing_behind`, `another_that_took_the_last_place_meanwhile`, `of_many_at_the_same_moment_only_as_many_as_allowed`, `opening_a_stopped_one_again_counts`. `test_phone`: `the_last_place_can_be_taken_while_the_owner_chooses`, `starting_an_agent_when_three_are_open_is_refused_with_who_is_open` | `gate/test_rules_going`: `three_go_on_at_once_and_the_first_that_were_approved_go_first`. `test_service_engine_together`: `the_owner_sets_how_many`, `six_go_all_the_way_and_no_more_than_allowed_is_ever_at_once` |
| A lower number ends nobody | `a_lower_limit_closes_nobody` | `test_service_engine_together`: `a_smaller_number_ends_nothing_and_counts_from_the_next_on` |
| One that's over, or failed to start, gives its place back | `a_closed_one_makes_room`, `a_failed_start_gives_its_place_back` | `test_service_engine`: `stopping_the_first_for_good_lets_the_second_begin`. `test_service_engine_together`: `a_smaller_number_ends_nothing_and_counts_from_the_next_on`, where a place comes free as others are held |
| One is never counted twice | `the_same_one_is_not_counted_twice` | `gate/test_rules_going`: `one_that_is_at_it_keeps_its_place_and_so_does_one_between_two_steps` |

Old: `a_narrow_panel_still_says_what_to_do`, `a_limit_of_one_reads_well`, `only_developers_and_designers_count`, `each_project_has_its_own`, `one_that_cannot_be_seen_counts_until_it_is_closed`.

### Mixed: going on with a conversation

`test_open_again`.

| The rule that lasts | Tested by, until now | On the new ae |
| --- | --- | --- |
| An agent that stopped goes on with its own conversation, and is told to look at how things are now | `an_agent_that_stopped_picks_up_its_conversation`, `it_is_picked_up_after_the_whole_window_went`, `one_that_died_while_opening_keeps_its_conversation`, `an_agent_that_goes_on_is_told_to_look_at_what_changed` | `test_service_workers`: `goes_on_with_its_conversation`. `test_service_engine`: `ae_that_ends_and_starts_again_goes_on_where_it_was`. `gate/test_rules_going`: `one_that_goes_on_is_told_why` |
| Never with a conversation about other work, in another role or of another AI tool | `only_its_own_conversation_is_picked_up`, `other_work_in_the_same_worktree_inherits_nothing`, `a_worktree_made_again_is_a_new_start`, `a_worktree_made_again_is_still_a_new_start_the_next_time` | `gate/test_rules_workflow`: `a_conversation_is_not_carried_on_by_another_ai_tool`, `a_builder_can_go_on_with_its_own_conversation_but_not_a_reviewers`. `gate/test_service_work`: `changing_it_halfway_begins_every_stage_again` |
| A reviewer is always new to the work | `a_reviewer_is_always_new_to_the_work`, `a_branch_opened_by_name_alone_is_never_for_a_reviewer` | `gate/test_rules_workflow`: `a_reviewer_that_had_any_part_in_it_is_refused`. `gate/test_engine_guards`: `a_reviewer_that_is_not_new_is_ended_and_another_begins` |
| All that was said to it while it was stopped reaches it, in order and once | `messages_from_while_it_was_stopped_arrive_after_its_first_once_each` | **`test_service_kept_words`: `all_that_was_said_while_it_was_stopped_reaches_it_once_and_in_order`** |
| A conversation that the AI tool no longer has is said to be gone. Nothing is made up in its place, and what was said still waits | `a_conversation_that_has_gone_is_reported` | `test_service_workers`: `a_conversation_that_is_gone_is_lost_and_not_begun_again`. **`test_service_kept_words`: `it_still_waits_if_the_conversation_turns_out_to_be_gone`** |
| Two agents are never in one conversation or worktree | `one_that_is_open_is_not_opened_or_asked_about`, `one_that_may_still_be_open_is_not_opened_twice`, `where_ae_cannot_see_an_agent_its_conversation_is_left_alone` | `gate/test_rules_workflow`: `nothing_starts_twice_or_while_it_is_held_or_over`, `what_was_going_on_is_looked_at_before_anything_is_done_again` |
| What changed while the owner was choosing counts over their choice | `what_was_opened_while_the_owner_was_asked_is_not_picked_up` | `test_service_engine`: `the_choice_of_a_tool_counts_only_for_how_it_was_then`, `carrying_on_does_not_stop_an_agent_that_had_just_begun` |
| It goes on with the model that's chosen now | `the_model_and_effort_are_todays_for_the_level_asked_for` | `gate/test_service_work`: `changing_only_an_ai_tool_keeps_what_is_finished`. `session_contract`: `says_which_model_and_effort_it_really_ran_with` |

Old, about the command's options, its words and quick tasks: `what_is_not_said_is_as_it_was`, `a_quick_task_picks_up_its_conversation`, `open_knows_a_quick_task`, `a_ticket_makes_a_developer_of_a_quick_task`, `new_starts_a_new_conversation`, `new_starts_a_quick_task_afresh_too`, `a_first_opening_says_nothing_of_a_conversation`, `an_agent_from_before_worktrees_were_told_apart_is_picked_up`, `in_json_its_status_is_the_latest`, `in_json_it_says_which_and_why`, `at_a_terminal_the_owner_is_asked`, `a_quick_task_started_afresh_can_be_told_what_to_do`, `leaving_the_question_opens_nothing`, `without_a_ticket_there_is_none_to_read`, `a_quick_task_that_goes_on_waits_for_the_owner`.

### Mixed: opening one

`test_terminal_commands`, `test_tasks`, and those in other files.

| The rule that lasts | Tested by, until now | On the new ae |
| --- | --- | --- |
| Each piece of work has a worktree of its own, from what's on main now | `open_makes_a_worktree_and_an_agent_in_it`, `open_works_from_a_worktree_too` | `test_service_merging`: `work_begins_from_main_on_a_branch_of_its_own` |
| The owner's choice of model and effort is what the agent gets | `role_and_level_pick_the_model_effort_and_permissions` | `test_service_team`: `the_models_are_the_ones_from_the_settings`. `gate/test_sessions`: `passes_on_what_the_owner_chose` |
| Whatever fails as an agent starts, no work is lost and it can be tried again | `a_failed_open_keeps_the_worktree_and_can_be_run_again`, `nothing_is_made_when_the_terminal_is_not_ready`. `test_phone`: `a_start_that_fails_leaves_nothing_behind`, `a_start_that_fails_never_takes_work_with_it` | `test_service_engine`: `if_ae_cannot_do_a_step_of_its_own_it_asks`, `a_tool_that_is_there_again_goes_on`. `gate/test_it_comes_back`: `as_it_makes_the_worktree` |
| The same work never begins twice | `an_open_agent_is_not_opened_twice`. `test_phone`: `a_ticket_that_has_started_meanwhile_is_not_started_again` | `gate/test_page_to_agents`: `a_ticket_has_one_piece_of_work_which_can_be_changed`. `gate/test_rules_workflow`: `nothing_starts_twice_or_while_it_is_held_or_over` |
| Stopping one stops only that one, and its files stay | `close_closes_only_that_agent_and_keeps_its_folder` | `gate/test_not_in_each_others_way`: `what_the_owner_does_to_one_touches_no_other`. `gate/test_nothing_is_lost`: `whatever_stops_an_agent_its_files_stay` |
| Whatever a ticket is called, its work can have a branch and a folder | `a_name_that_cannot_be_used_leaves_nothing_behind`. `test_start`: `a_name_is_made_from_what_should_be_done` | **`test_service_names`: `whatever_a_ticket_is_called_its_work_can_have_a_branch_and_a_folder`** |
| New work never takes a name, branch or folder that's there already | `test_start`: `a_quick_task_gets_a_name_of_its_own`, `nor_does_it_take_the_name_of_an_agent_whose_worktree_is_gone` | `gate/test_nothing_is_lost`: `work_never_begins_on_a_branch_or_in_a_folder_that_is_there_already` |
| Where the work may go is settled by the owner before any begins, and never guessed. An agent can't answer that | `a_new_project_is_asked_its_questions_before_a_task`, `an_agent_cannot_answer_a_new_projects_questions` | `gate/test_page_to_agents`: `a_project_is_off_until_the_owner_says_yes_for_that_one`, `whether_it_leaves_the_laptop_is_never_guessed` |
| Work that stays on the laptop asks nothing of GitHub | `a_project_that_stays_here_has_no_pull_requests` | `gate/test_only_what_was_approved_is_merged`: `work_that_stays_on_this_laptop_is_never_pushed_whatever_else_says_so`. `test_service_merging`: `origin_hears_nothing_of_work_that_stays_here` |
| A reviewer reads exactly the commit it's asked about | `review_opens_an_agent_that_has_the_pull_requests_commits` | `gate/test_service_copies`: `it_is_exactly_that_commit_whatever_is_in_the_worktree` |
| No worker merges, or pushes to main, whoever opened it | `gate/test_safeguards`: `who_works_for_a_lead_is_told_what_main_is_called`, `the_main_branch_can_have_any_name`, `work_that_stays_on_the_laptop`, `an_agent_opened_while_origin_cannot_be_reached_has_limits_too`, `only_a_quick_task_goes_without_when_the_owner_opens_it`, `a_review_that_the_owner_asks_for_has_limits`, `a_quick_task_that_an_agent_opens_cannot_merge_or_push_to_main`, `an_agent_that_opens_the_owners_quick_task_again_gives_it_limits` | `gate/test_rules_worker`: `no_worker_pushes_merges_or_changes_a_ticket`. `gate/test_engine_guards`: `only_the_repair_of_a_conflict_may_merge_and_it_starts_by_itself`. `gate/test_worker_limits`: `what_it_may_never_run_is_refused_without_asking` |

Old:

- In `test_terminal_commands`: `open_answers_in_json`, `open_outside_a_project_is_refused`, `open_before_setup_says_so`, `open_without_the_skill_leaves_nothing_behind`.
- In `test_tasks`: `the_old_commands_are_gone`, `task_asks_nothing_without_a_terminal`, `a_task_needs_no_skill`, `a_task_outside_a_project_is_refused`, `what_a_quick_task_is_told`, `a_finished_review_can_be_tidied_up_though_the_pull_request_is_open`, `a_pull_request_that_is_not_there_leaves_nothing_behind`, `review_without_gh_says_what_it_needs`.
- In `test_start`: `a_stopped_agent_is_opened_again_as_was_chosen`.
- In `test_commands`: `roles_and_levels_are_checked`.
- In `test_panel`: `a_quick_task_is_named_from_what_it_should_do`, `a_quick_task_from_something_else_asks_which_project_first`, `what_was_typed_is_still_there_when_it_fails`, `a_stopped_agent_can_be_opened_again_either_way`.
- In `test_phone`: `where_there_is_something_to_type_0_and_enter_go_back`, `an_agent_starts_on_a_ticket_and_the_lead_is_told`, `only_tickets_that_can_start_are_offered`.
- In `gate/test_safeguards`: `a_quick_task_that_the_owner_opens_has_none`, `the_owners_quick_task_has_none_when_it_goes_on`, `a_quick_task_from_the_panel_has_none`. On the new ae nobody goes without limits.

### Mixed: what a worker is told

`test_briefing`, which isn't marked `old` yet.

| The rule that lasts | Tested by, until now | On the new ae |
| --- | --- | --- |
| Each agent is told its role, its work, and what it has to do | `each_role_is_told_its_ticket_and_where_its_instructions_are` | `test_service_workers`: `is_told_what_its_role_is`. `gate/test_rules_going`: `a_builder_is_told_what_was_agreed_and_what_the_owner_added`, `a_reviewer_is_told_the_commit_and_nothing_that_others_found` |
| It knows how the work is checked, or that nothing does. What's run is all that the owner saw | `how_the_work_is_checked`, `checks_on_several_lines_stay_separate_commands` | `gate/test_rules_going`: `a_builder_is_told_to_leave_all_the_checks_to_ae`, `a_reviewer_of_a_project_without_checks_is_told_so`. `gate/test_rules_switch`: `an_offer_that_is_not_whole_is_refused`. A command on several lines is refused there |
| Every piece of work is reviewed by someone new to it | `who_reviews` | `test_service_engine`: `both_reviews_are_by_new_sessions_of_the_other_tool` |
| An agent knows what the project's notes say | `the_projects_notes` | The lead: **`test_service_told_before`: `a_lead_is_told_where_the_projects_notes_are_and_may_read_them`**. **Builders and reviewers: see below** |

Old: `without_a_ticket_an_agent_waits_for_the_lead`, `it_is_one_line_whatever_the_settings_hold`, `a_reviewers_usual_model_and_effort_are_not_named`, `no_agent_starts_without_its_instructions`.

Later, with the lead in a terminal: `the_lead_starts_the_skill_itself`, `a_lead_knows_where_its_handover_goes`, `a_lead_that_takes_over_reads_it_and_waits`, `what_the_owner_wants_is_the_answer_it_would_wait_for`, `who_approves_merges`, `whether_the_work_stays_on_this_laptop`, `the_owner_approves_every_merge_on_the_laptop`, `how_many_agents_at_once`.

### Later

These begin with `ae open` or `ae task`, but they're about `ae finish`, `ae focus`, `ae close` and `ae send`, which stay for now. **Before workers go, they need another way to begin:** an agent made with `agents.launch`, and a worktree made with `worktrees.make`.

- In `test_terminal_commands`: `a_message_to_a_lead_ae_did_not_open_says_where_to_put_it`, `focus_goes_to_the_agent`, `only_agents_ae_opened_can_be_closed`, `finish_closes_the_agent_and_forgets_it`, `finish_closes_nothing_when_work_could_be_lost`, `finish_removes_nothing_when_the_agent_cannot_be_closed`, `finish_leaves_an_agent_of_that_name_somewhere_else_alone`, `a_new_message_that_is_too_long_is_refused_and_not_kept`, `finish_closes_the_agent_whatever_capitals_its_name_is_typed_in`, `finish_closes_every_agent_in_the_folder`.
- In `test_tasks`: `finish_takes_the_name_that_lists_show`, `a_name_that_fits_two_worktrees_is_refused`, `nor_is_one_taken_from_another_project`.
- In the set, which must not lose them: `gate/test_tidying_loses_nothing`: `it_is_kept_too_if_main_loses_it_while_the_agent_closes`, `what_an_agent_does_as_it_closes_is_kept`.
- Also several in `test_start`, `test_break`, `test_panel`, `test_panel_break`, `test_phone` and `test_tidy_up`. They're in the second part of this list.

## Not kept by the new ae

Each needs a decision before the old test goes.

1. **Files with secrets other than `.env`.** The lead dev could open none of the usual ones, by a long list of names (`worktrees.SECRETS`). The new ae shuts sign-ins in the home folder, and `.env` files by name. In a project's folder an agent, and the checks, can read `server.pem`, `service_account.json`, `prod.env`, and what's in `.envs/` or `secrets/`. Tried on a Mac with made-up files, with the checks: each was read, and `.env` wasn't. Agents get the same list of names.
2. **The project's notes.** In the terminal every developer and reviewer was told where they are. On the new ae only the lead is. A builder and a reviewer aren't told, and couldn't open them, as ae's settings folder is shut to them. A rule in the notes only reaches them if the lead puts it in what's agreed.
3. **Files with secrets in a commit.** ae never committed one for the owner. On the new ae the agents commit by themselves, and ae doesn't look at what's in it. Tried with made-up files: a builder committed `server.pem` and `prod.env`, the question about the merge didn't mention them, and after the yes both were on main. The only place to see them is the list of changed files.

Three things the terminal ae can do have no place in the new one. They aren't rules, but they go with workers in terminals: a **quick task** without a ticket or a review, **`ae review`** for someone else's pull request, and the setting that lets **a lead merge small fixes** by itself. On the new ae the owner approves every merge.
