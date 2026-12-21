/* 트리 깊이 계산. 각 단계에서 노드 이름을 정규화하기 위해 로컬 버퍼를 쓴다. */
#include <string.h>

static int walk(int remaining) {
    char name[4096];
    memset(name, 'n', sizeof(name));
    name[sizeof(name) - 1] = 0;
    if (remaining == 0) {
        return (int)strlen(name) > 0;
    }
    return 1 + walk(remaining - 1) + (name[0] == 'x');
}

int tree_depth(int levels) {
    return walk(levels);
}
