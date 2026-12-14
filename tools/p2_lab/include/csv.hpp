// P2 的 RAII 层：CSV 读写各一个类，析构即关闭
//
// 为什么不用裸 FILE*：忘记 fclose 不会立刻报错，等到几千个文件描述符耗尽才崩，
// 而且崩的位置离出错点十万八千里。RAII 把「关闭」绑在对象生命周期上，忘不掉。
#pragma once

#include <fstream>
#include <string>
#include <vector>

namespace odomlab {

class CsvReader {
 public:
  explicit CsvReader(const std::string& path);
  ~CsvReader() = default;

  CsvReader(const CsvReader&) = delete;             // 文件句柄不该被拷贝
  CsvReader& operator=(const CsvReader&) = delete;

  // 读一行并按逗号拆开；文件读完返回 false
  bool next(std::vector<std::string>& cols);

  bool ok() const { return static_cast<bool>(in_); }

 private:
  std::ifstream in_;
};

class CsvWriter {
 public:
  explicit CsvWriter(const std::string& path);
  ~CsvWriter();                                      // 析构里 flush + close

  CsvWriter(const CsvWriter&) = delete;
  CsvWriter& operator=(const CsvWriter&) = delete;

  void row(const std::string& line);

 private:
  std::ofstream out_;
};

}  // namespace odomlab
