# Security policy

Please do not report security problems in public issues.

Use GitHub's private vulnerability reporting: **Security → Report a vulnerability** on
https://github.com/tarisoy/flaplog. If that button is missing, open an issue that says only
"security contact needed" and we will reply with a private channel.

## What counts

flaplog runs with a token that can write to a repository, and reads what others wrote: JUnit reports and the files next to them, artifacts (`backfill`), and names of workflows, jobs and steps (`scan`). Please report it if any of that can

- run something, or send or show the token;
- write anything but the history on the data branch and flaplog's own comment;
- put a link, an image, a mention or hidden text into a comment or a job summary;
- turn a red build green, or count as proof about a commit that was not tested.

Not a hole in flaplog: what tests do in the job that runs them, and what people with write access put on the data branch. flaplog has to trust both.

flaplog is pre-1.0; fixes go into the latest version only.
