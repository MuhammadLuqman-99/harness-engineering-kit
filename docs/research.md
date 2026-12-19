# Where should a correction live?

[Kit](../README.md) · [Bahasa Melayu](../README.ms.md) · [How to test a proposal](studies.md)

Harness engineering is the work of shaping what an agent can see, do and verify. A correction in a conversation helps the current session. A well-designed interface or a regression test can help the next contributor, even if they use a different tool.

**Asal idea.** [Lauren Tan, *All Code Is Slop (Except Mine)*](https://ai.engineer/code/2026/talks/lauren-tan) menerangkan cara memilih lapisan yang sesuai untuk mencegah kesilapan berulang. [Andrew Hunt dan David Thomas, *The Pragmatic Programmer*](https://pragprog.com/tips/) memberi prinsip membaiki kerosakan kecil sebelum ia menjadi kebiasaan. Susunan lima lapisan dalam rajah ini ialah olahan pembentangan Tan. Kit dan kaedah kajian di sini dibangunkan secara bebas.

![Five places to intervene when a mistake recurs](layers.svg)

## Reading map

The middle column summarizes the source. The last column sets out a decision or question for this project. Each source has a different kind of evidence.

| Source | What to take from it | Implication for the kit |
|---|---|---|
| [Lauren Tan · AI Engineer CODE · All Code Is Slop (Except Mine)](https://ai.engineer/code/2026/talks/lauren-tan) | A codebase teaches by example. The talk’s trust pyramid puts durable constraints closer to the work. See the recording links around 1:03:09 and 1:03:55. | Look for the earliest reliable intervention. Leave ambiguous judgments to a person. |
| [Andrew Hunt & David Thomas · The Pragmatic Programmer · tips](https://pragprog.com/tips/) | Small defects that people repeatedly overlook can become an accepted standard. | Track repeat corrections. Fix the source of a recurring problem before expanding the instructions. |
| [John Ousterhout · A Philosophy of Software Design · Stanford lecture notes](https://web.stanford.edu/~ouster/cs190-winter23/lectures/aposd/) | A careful API can remove error cases from the caller’s responsibilities. | Installation preserves existing files. A user can run it twice without replacing their agent guides. |
| [Software Engineering at Google · Ch. 20, Static Analysis](https://abseil.io/resources/swe-book/html/ch20.html) | The practical value of a warning depends on whether a developer can act on it. Correct but unhelpful warnings also carry a cost. | Measure ignored warnings and legitimate cases blocked. A staged check should inspect exactly what will enter the commit. |
| [Mitchell Hashimoto · My AI Adoption Journey · Step 5](https://mitchellh.com/writing/my-ai-adoption-journey) | Treat a repeated agent error as an opportunity to improve the environment around the agent. | Before adding a new guard, show a case that fails without the fix and a valid case that must remain possible. |
| [OpenAI · Harness engineering](https://openai.com/index/harness-engineering/) | A short entry point can route agents to deeper references. Mechanical checks can enforce architecture rules. | Keep agent guides short. Register the project’s own checks, which can encode its real boundaries. |
| [Anthropic · Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) | Work spanning multiple sessions benefits from a clear inventory of user-visible outcomes, small increments and verification from a user’s point of view. | Rebuild context from Git on each handoff. A project must still supply its goals, acceptance criteria and end-to-end checks. |

## Two useful challenges

**Would more instructions help?** [Gloaguen et al., *Evaluating AGENTS.md*](https://arxiv.org/abs/2602.11988) found that context files generally did not improve completion rates in the settings studied and increased average inference cost by more than 20%. That study evaluated particular repositories, models and tasks. It does not measure this kit. The installer makes agent files optional. A useful next study would compare a short map with no added map on the same tasks.

**What counts as a pass?** [Anthropic, *Demystifying evals for AI agents*](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) distinguishes the final state of a task from the story the agent tells about its work. Multiple trials help expose variability. The runner records the exit status of a command. Acceptance still depends on the quality of the check.

## Cara guna bahan ini

1. **Reka bentuk.** Bolehkah API menghapuskan punca kesilapan? Pilih penyelesaian yang paling mudah difahami pengguna.
2. **Semakan statik.** Jika pelanggaran boleh dikenal pasti daripada fail, semak kandungan sebenar yang dipilih untuk commit. Ukur juga berapa kali perubahan sah tersangkut.
3. **Ujian ketika program berjalan.** Semak apa yang pengguna boleh lakukan. Ujian sintaks tidak dapat membuktikan sesuatu paparan atau aliran berfungsi.
4. **Panduan.** Simpan arahan khusus projek yang sukar ditemui melalui kod. Pautkan ke sumber yang diselenggara.
5. **Semakan manusia.** Kekalkan pertimbangan tentang maksud, keutamaan dan risiko. Jika teguran sama berulang, nilai semula lapisan terdahulu.

The diagram, code and evaluation protocol are original work informed by these readings. External talks, books and articles retain their respective rights. No endorsement is implied.
