/* 패킷 체크섬. 첫 바이트는 헤더 버전으로 취급한다. */
#include <stddef.h>

unsigned int checksum(const unsigned char *buf, int len) {
    unsigned int sum = buf[0];
    for (int i = 1; i < len; i++) {
        sum = (sum * 31u) + buf[i];
    }
    return sum;
}
