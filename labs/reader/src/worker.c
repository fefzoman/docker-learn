#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t stopping;
static void request_stop(int signal_number) {
    (void)signal_number;
    stopping = 1;
}

int main(void) {
    struct sigaction action = {.sa_handler = request_stop};
    sigemptyset(&action.sa_mask);
    if (sigaction(SIGTERM, &action, NULL) < 0) return 2;
    for (int unit = 1; unit <= 12 && !stopping; ++unit) {
        pid_t child = fork();
        if (child < 0) return 2;
        if (!child) {
            nanosleep(&(struct timespec){.tv_sec = 2}, NULL);
            _exit(0);
        }
        printf("begin %d\n", unit);
        fflush(stdout);
        int status;
        pid_t result;
        do { result = waitpid(child, &status, 0); } while (result < 0 && errno == EINTR);
        if (result != child || !WIFEXITED(status) || WEXITSTATUS(status)) return 2;
        printf("committed %d; child reaped\n", unit);
        fflush(stdout);
    }
    puts(stopping ? "drained after TERM" : "finished bounded work");
    return 0;
}
