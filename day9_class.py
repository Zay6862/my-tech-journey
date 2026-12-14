class Record:
    def __init__(self, topic, hours):
        self.topic = topic
        self.hours = hours
        
    def show(self):
                print(f"主题：{self.topic}, 时长：{self.hours}小时")
r1 = Record("函数", 2)
r2 = Record("文件读写", 1.5)
r1.show()
r2.show()