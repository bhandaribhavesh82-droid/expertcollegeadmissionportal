#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define TABLE_SIZE 100
#define MAX_HEAP 100

typedef struct Student {
    int id;
    char name[50];
    float score;
    char branch[20];
    int allocated;
    struct Student* next;
} Student;

Student* hashTable[TABLE_SIZE];
Student* maxHeap[MAX_HEAP];
int heapSize = 0;

int hashFunc(int id) {
    return id % TABLE_SIZE;
}

void swap(Student** a, Student** b) {
    Student* temp = *a;
    *a = *b;
    *b = temp;
}

void heapifyUp(int index) {
    while (index > 0) {
        int parent = (index - 1) / 2;
        if (maxHeap[index]->score > maxHeap[parent]->score) {
            swap(&maxHeap[index], &maxHeap[parent]);
            index = parent;
        } else {
            break;
        }
    }
}

void heapifyDown(int index) {
    int largest = index;
    int left = 2 * index + 1;
    int right = 2 * index + 2;

    if (left < heapSize && maxHeap[left]->score > maxHeap[largest]->score)
        largest = left;
    if (right < heapSize && maxHeap[right]->score > maxHeap[largest]->score)
        largest = right;

    if (largest != index) {
        swap(&maxHeap[index], &maxHeap[largest]);
        heapifyDown(largest);
    }
}

__declspec(dllexport) int add_student(int id, const char* name, float score, const char* branch) {
    int idx = hashFunc(id);
    Student* curr = hashTable[idx];
    while (curr != NULL) {
        if (curr->id == id) return 0;
        curr = curr->next;
    }

    Student* s = (Student*)malloc(sizeof(Student));
    s->id = id;
    strncpy(s->name, name, 49);
    s->name[49] = '\0';
    s->score = score;
    strncpy(s->branch, branch, 19);
    s->branch[19] = '\0';
    s->allocated = 0;
    s->next = hashTable[idx];
    hashTable[idx] = s;

    if (heapSize < MAX_HEAP) {
        maxHeap[heapSize] = s;
        heapifyUp(heapSize);
        heapSize++;
    }
    return 1;
}

__declspec(dllexport) int search_student(int id, char* outName, float* outScore, char* outBranch, int* outAllocated) {
    int idx = hashFunc(id);
    Student* curr = hashTable[idx];
    while (curr != NULL) {
        if (curr->id == id) {
            strcpy(outName, curr->name);
            *outScore = curr->score;
            strcpy(outBranch, curr->branch);
            *outAllocated = curr->allocated;
            return 1;
        }
        curr = curr->next;
    }
    return 0;
}

__declspec(dllexport) int allocate_top_student(int* outId, char* outName, float* outScore, char* outBranch) {
    if (heapSize == 0) return 0;

    Student* top = maxHeap[0];
    top->allocated = 1;

    *outId = top->id;
    strcpy(outName, top->name);
    *outScore = top->score;
    strcpy(outBranch, top->branch);

    maxHeap[0] = maxHeap[heapSize - 1];
    heapSize--;
    heapifyDown(0);

    return 1;
}

__declspec(dllexport) int get_pending_count() {
    return heapSize;
}